"""Checklist phases: Workshop/<NN_phase>/NN_<tab>/*.html -> Workshop/00_other-repo-tools/checklists/<phase>/NN_<tab>.json (one file per tab).
Tab and subtab names come from the shell (layout.html, DESIGN_SECONDARY). Content comes from the pages.
Stops if any checkpoint in the HTML is missing from the JSON."""
import os, re, json, html, collections, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from work_order import parse as parse_work_order, SCHEMA_DEF as WORK_ORDER_DEF
WS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ROOT = os.path.dirname(WS)
OUT = os.path.join(WS, "00_other-repo-tools", "checklists", PHASE)  # copy-ready project kit
VERSION = "1.0.0"

def txt(x): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).replace(" .", ".").replace(" ,", ",").strip()
def split_cite(sub):
    t = sub.rstrip()
    if t.endswith("."): t = t[:-1]
    if not t.endswith(")"): return sub.strip(), ""
    d = 0
    for i in range(len(t) - 1, -1, -1):
        if t[i] == ")": d += 1
        elif t[i] == "(":
            d -= 1
            if d == 0: return t[:i].rstrip(), t[i+1:-1].strip()
    return sub.strip(), ""

# shell: tab list + subtab labels
shell = open(os.path.join(ROOT, "layout.html"), encoding="utf-8").read()
block = shell[shell.index("var " + SHELL_VAR):]
block = block[:block.index("];")]
TABS = []
for m in re.finditer(r'\{ id: "([^"]+)", label: "([^"]+)", dir: "([^"]+)", first: "[^"]+", pages: (\[.*?\]) \}', block):
    TABS.append({"id": m.group(1), "label": m.group(2), "dir": m.group(3), "pages": json.loads(m.group(4))})

LEVEL = re.compile(r'<div[^>]*class="section-divider"[^>]*>\s*<span[^>]*>((?:Level |[A-Z]+ L)([0-9]+) — (.*?))</span>', re.S)
PILL = re.compile(r'<div class="pill"[^>]*>\s*([0-9]+) (?:&middot;|·) (.*?)</div>'
                  r'|<div class="section-divider dg-[a-z]+"[^>]*>\s*<span[^>]*>([0-9]+) (?:&middot;|·) (.*?)</span>', re.S)
CP = re.compile(r'<li>(?:(?!</li>).)*?<strong>([0-9]+\.[0-9]+) (?:&middot;|·) (.*?)</strong>(.*?)</li>', re.S)

def read_page(path, label, order):
    t = open(path, encoding="utf-8").read()
    body = t[t.index("<section"):t.rindex("</section>")]
    page = {"order": order, "label": label, "page": os.path.relpath(path, ROOT),
            "title": txt(re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S).group(1)) if "<h1" in body else label,
            "lead": txt(re.search(r'<p class="lead"[^>]*>(.*?)</p>', body, re.S).group(1)) if 'class="lead"' in body else "",
            "levels": []}
    toks = sorted([(m.start(), "L", m) for m in LEVEL.finditer(body)] + [(m.start(), "G", m) for m in PILL.finditer(body)]
                  + [(m.start(), "C", m) for m in CP.finditer(body)], key=lambda x: x[0])
    lvl = grp = None; n = 0
    for _, kind, m in toks:
        if kind == "L":
            lvl = {"level": int(m.group(2)), "label": txt(m.group(1)), "title": txt(m.group(3)), "groups": []}
            page["levels"].append(lvl); grp = None
        elif kind == "G":
            if lvl is None:
                lvl = {"level": 0, "label": "", "title": "", "groups": []}; page["levels"].append(lvl)
            gno, gtitle = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            grp = {"group": int(gno), "title": txt(gtitle), "checkpoints": []}; lvl["groups"].append(grp)
        else:
            if lvl is None:
                lvl = {"level": 0, "label": "", "title": "", "groups": []}; page["levels"].append(lvl)
            gid = int(m.group(1).split(".")[0])
            if grp is None or (grp["checkpoints"] and int(grp["checkpoints"][-1]["id"].split(".")[0]) != gid):
                grp = {"group": gid, "title": "", "checkpoints": []}; lvl["groups"].append(grp)  # group with no own heading
            elif grp["group"] == 0: grp["group"] = gid
            rest = m.group(3)
            where = re.search(r'<div class="check-where">(.*?)</div>', rest, re.S)
            if where: rest = rest[:where.start()]
            sub = txt(rest.split('<div class="sub">', 1)[1]) if '<div class="sub">' in rest else ""
            cond, cite = split_cite(sub)
            c = {"id": m.group(1), "title": txt(m.group(2)), "condition": cond, "citation": cite}
            if where: c["where"] = txt(where.group(1))
            grp["checkpoints"].append(c); n += 1
    for L in page["levels"]: L["groups"] = [g for g in L["groups"] if g["checkpoints"]]
    page["levels"] = [L for L in page["levels"] if L["groups"]]
    page["references"] = [dict(zip(("source", "whatItDoes", "point"), map(txt, r)))
                          for r in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>", body, re.S)]
    sb = re.search(r"Standards basis: (.*?)</p>", body, re.S)
    page["standardsBasis"] = [x.strip() for x in txt(sb.group(1)).split(" · ")] if sb else []
    wo = parse_work_order(t, os.path.relpath(path, ROOT))
    if wo: page["workOrder"] = wo
    expected = len(re.findall(r'<strong>[0-9]+\.[0-9]+ (?:&middot;|·) ', body))
    assert n == expected, f"{path}: {expected} checkpoints in HTML, {n} read"
    return page, n

os.makedirs(OUT, exist_ok=True)
total = 0; report = collections.Counter(); written = []
for ti, tab in enumerate(TABS, 1):
    subtabs = []; order = 0; tab_n = 0
    for entry in tab["pages"]:
        if len(entry) == 3:                       # subtab with its own sections (4th level)
            for f, lab in entry[2]:
                order += 1
                p, n = read_page(os.path.join(ROOT, tab["dir"], entry[0], f), f"{entry[1]} · {lab}", order)
                subtabs.append(p); tab_n += n
        else:
            order += 1
            p, n = read_page(os.path.join(ROOT, tab["dir"], entry[0]), entry[1], order)
            subtabs.append(p); tab_n += n
    for p in subtabs:
        for L in p["levels"]:
            for G in L["groups"]:
                for c in G["checkpoints"]:
                    tc = re.sub(r"[‘'“\"][^’'”\"]{1,30}[’'”\"]|\b[A-Z]{2,}s\b|\bvs\.?\b|\b[0-9]+(?:\.[0-9]+)?\s?(?:ms|s|dp|px|KB|MB|GB|kB|h|d)\b|\be\.g\.|[a-z0-9_./-]*\.(?:md|json|yaml|yml|csv|sql|dsl|txt|html|xml|arb|dart)\b|[a-z_]+/", " ", c["title"])
                    if re.search(r"[a-z]", tc): report["titles with lower-case letters"] += 1
                    if not c["citation"]: report["checkpoints without a citation"] += 1
    slug = os.path.basename(tab["dir"])
    doc = {"$schema": "./checklist.schema.json", "checklistVersion": VERSION, "phase": PHASE,
           "tab": {"order": ti, "id": tab["id"], "label": tab["label"], "folder": tab["dir"]},
           "source": "Architecture Flow · " + tab["dir"] + " · built by Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py design",
           "checkpointCount": tab_n, "subtabs": subtabs}
    out = os.path.join(OUT, slug + ".json")
    with open(out, "w", encoding="utf-8") as fh: json.dump(doc, fh, indent=2, ensure_ascii=False); fh.write("\n")
    written.append((slug, len(subtabs), tab_n)); total += tab_n
tpl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "checklist.schema.template.json"), encoding="utf-8"))
tpl["title"] = f"{PHASE.capitalize()} checklist (one {PHASE.capitalize()} tab)"
tpl["properties"]["phase"] = {"const": PHASE}
tpl["properties"]["tab"]["properties"]["order"]["maximum"] = len(TABS)
tpl["properties"]["tab"]["properties"]["folder"]["pattern"] = "^Workshop/" + PHASE_DIR + "/[0-9]{2}_[a-z-]+$"
tpl["$defs"]["subtab"]["properties"]["workOrder"] = WORK_ORDER_DEF
tpl["$defs"]["subtab"]["properties"]["page"]["pattern"] = "^Workshop/" + PHASE_DIR + "/.+\\.html$"
with open(os.path.join(OUT, "checklist.schema.json"), "w", encoding="utf-8") as fh: json.dump(tpl, fh, indent=2, ensure_ascii=False); fh.write("\n")
for s, p, n in written: print(f"  {s:26} {p:3} subtabs {n:5} checkpoints")
print(f"{len(written)} files · {sum(p for _, p, _ in written)} subtabs · {total} checkpoints · to fix in the HTML later: {dict(report)}")
