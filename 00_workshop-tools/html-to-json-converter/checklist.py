"""Checklist phases: <01_workshop-shared or 02_workshop-fullstack>/<NN_phase>/NN_<tab>/*.json -> 00_other-repo-tools/fullstack/tools/workshop-kit/checklists/<NN_phase>/NN_<tab>.json (one file per tab).
Tab and subtab names come from the workshop menu (workshops.json). Content comes from the pages.
Stops if any checkpoint of a page is missing from the JSON."""
import os, re, json, html, collections, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from work_order import parse as parse_work_order, SCHEMA_NO_LINKS as WORK_ORDER_DEF
WS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "02_workshop-fullstack"))
ROOT = os.path.dirname(WS)
KIND = globals().get("KIND", "fullstack")  # workshop kind: fullstack or quant
OUT = os.path.join(WS, "..", "00_other-repo-tools", KIND, "tools", "workshop-kit", "checklists", PHASE_DIR)  # copy-ready project kit
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from map_version import map_version
from kit_ref import to_kit, SUBTAB
from output_rule import OUTPUT_RULE, RULE_SCHEMA, EVIDENCE, MAX_ANSWER
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pages"))
from pages import html_of, menu
VERSION = map_version()  # root version.js

INLINE = re.compile(r"</?(?:code|strong|em|b|i|span|a|kbd|sub|sup|mark|small)(?:\s[^>]*)?>", re.I)
def txt(x):
    """HTML to plain text: inline tags vanish without a space, block tags become a space; a space before . or , is removed only at a word end."""
    t = re.sub(r"<[^>]+>", " ", INLINE.sub("", x))
    t = re.sub(r"\s+", " ", html.unescape(t))
    return re.sub(r" ([.,])(?=\s|$)", r"\1", t).strip()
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

PHASE_LABEL = next((p["label"] for p in menu(KIND)["primary"] if p["id"] == PHASE), PHASE.capitalize())
TABS = [{"id": t["id"], "label": t["label"], "dir": t["dir"], "pages": t["pages"]} for t in menu(KIND)["tabs"][PHASE]]

LEVEL = re.compile(r'<div[^>]*class="section-divider"[^>]*>\s*<span[^>]*>((?:Level |[A-Z]+ L)([0-9]+) — (.*?))</span>', re.S)
PILL = re.compile(r'<div class="pill"[^>]*>\s*([0-9]+) (?:&middot;|·) (.*?)</div>'
                  r'|<div class="section-divider dg-[a-z]+"[^>]*>\s*<span[^>]*>([0-9]+) (?:&middot;|·) (.*?)</span>', re.S)
CP = re.compile(r'<li>(?:(?!</li>).)*?<strong>([0-9]+\.[0-9]+) (?:&middot;|·) (.*?)</strong>(.*?)</li>', re.S)

def read_model_levels(body):
    """Database model pages: level table (what each level holds) + Format / Bad example cards."""
    out = {}
    lc = re.search(r"<!-- level-content:start -->(.*?)<!-- level-content:end -->", body, re.S)
    if lc:
        head = [txt(h) for h in re.findall(r"<th>(.*?)</th>", lc.group(1), re.S)]
        out["levelTable"] = [dict(zip([h[0].lower() + h[1:] for h in head], map(txt, re.findall(r"<td>(.*?)</td>", r, re.S))))
                             for r in re.findall(r'<tr class="level-row">(.*?)</tr>', lc.group(1), re.S)]
    lf = re.search(r"<!-- level-format:start -->(.*?)<!-- level-format:end -->", body, re.S)
    if lf:
        for kind, key in (("Format", "format"), ("Bad example", "badExample")):
            m = re.search(r'<div class="pill[^"]*"[^>]*>' + kind + r'</div><h4>(.*?)</h4><p[^>]*>(.*?)</p><pre[^>]*>(.*?)</pre>', lf.group(1), re.S)
            if m: out[key] = {"title": txt(m.group(1)), "lead": txt(m.group(2)), "text": html.unescape(m.group(3))}
        sc = re.search(r'<div class="pill[^"]*"[^>]*>Schema</div><h4>.*?</h4><p[^>]*>(.*?)</p>', lf.group(1), re.S)
        if sc: out["schema"] = txt(sc.group(1))
        et = re.search(r'<table class="layer-table engine-types"><thead><tr>(.*?)</tr></thead><tbody>(.*?)</tbody>', lf.group(1), re.S)
        if et:
            engines = [txt(h) for h in re.findall(r"<th>(.*?)</th>", et.group(1), re.S)][1:]
            out["engineTypes"] = []
            for r in re.findall(r'<tr class="level-row">(.*?)</tr>', et.group(2), re.S):
                c = [txt(x) for x in re.findall(r"<td>(.*?)</td>", r, re.S)]
                dom, _, meaning = c[0].partition(" — ")
                out["engineTypes"].append({"domain": dom, "meaning": meaning, "types": {e: v.split(" · ") for e, v in zip(engines, c[1:])}})
        if "badExample" in out:
            out["badExample"]["marks"] = sorted(set(re.findall(r"B[0-9]+", out["badExample"]["text"])), key=lambda x: int(x[1:]))
    return out

MODEL_LEVELS_DEF = {"type": "object", "additionalProperties": False,
    "description": "Database model pages only: what each level holds, a correct file (format) and a wrong one (bad example, marks B1..Bn match the must-not-include checkpoints).",
    "properties": {
        "levelTable": {"type": "array", "items": {"type": "object", "additionalProperties": {"type": "string"}}},
        "schema": {"type": "string"},
        "engineTypes": {"type": "array", "items": {"type": "object", "required": ["domain", "meaning", "types"],
            "properties": {"domain": {"type": "string"}, "meaning": {"type": "string"},
                           "types": {"type": "object", "additionalProperties": {"type": "array", "items": {"type": "string"}}}}}},
        "format": {"$ref": "#/$defs/example"}, "badExample": {"$ref": "#/$defs/example"}}}
EXAMPLE_DEF = {"type": "object", "required": ["title", "lead", "text"], "additionalProperties": False,
    "properties": {"title": {"type": "string"}, "lead": {"type": "string"}, "text": {"type": "string"},
                   "marks": {"type": "array", "items": {"type": "string", "pattern": "^B[0-9]+$"}}}}

def read_page(path, label, order):
    t = html_of(path)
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
    ml = read_model_levels(body)
    if ml: page["modelLevels"] = ml
    expected = len(re.findall(r'<strong>[0-9]+\.[0-9]+ (?:&middot;|·) ', body))
    assert n == expected, f"{path}: {expected} checkpoints in HTML, {n} read"
    if "engineTypes" in page.get("modelLevels", {}):
        kit = json.load(open(os.path.join(WS, "..", "00_other-repo-tools", "fullstack", "tools", "workshop-kit", "drawdb", "engine-types.json"), encoding="utf-8"))
        want = [{"domain": d["domain"], "meaning": d["meaning"], "types": {e: kit["engines"][e]["typesPerDomain"][d["domain"]] for e in kit["engines"]}} for d in kit["domains"]]
        assert page["modelLevels"]["engineTypes"] == want, f"{path}: engine table differs from 00_other-repo-tools/fullstack/tools/workshop-kit/drawdb/engine-types.json — re-run the page update"
    if "badExample" in page.get("modelLevels", {}):
        titles = " ".join(c["title"] for L in page["levels"] for G in L["groups"] for c in G["checkpoints"])
        missing = [b for b in page["modelLevels"]["badExample"]["marks"] if f"({b})" not in titles]
        assert not missing, f"{path}: bad-example marks with no must-not-include checkpoint: {missing}"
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
    doc = {"$schema": "./checklist.schema.json", "checklistVersion": VERSION, "outputRule": OUTPUT_RULE, "phase": PHASE,
           "tab": {"order": ti, "id": tab["id"], "label": tab["label"]},
           "source": f"Architecture Map{' · Quant' if KIND == 'quant' else ''} · {PHASE_LABEL} › {tab['label']}",
           "checkpointCount": tab_n, "subtabs": subtabs}
    out = os.path.join(OUT, slug + ".json")
    with open(out, "w", encoding="utf-8") as fh: json.dump(to_kit(doc), fh, indent=2, ensure_ascii=False); fh.write("\n")
    written.append((slug, len(subtabs), tab_n)); total += tab_n
tpl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "checklist.schema.template.json"), encoding="utf-8"))
tpl["title"] = f"{PHASE_LABEL} checklist (one {PHASE_LABEL} tab)"
tpl["properties"]["phase"] = {"const": PHASE}
tpl["properties"]["outputRule"] = RULE_SCHEMA; tpl["required"].append("outputRule")
tpl["$defs"]["checkpoint"]["properties"]["evidence"]["pattern"] = EVIDENCE
for k in ("evidence", "reason"): tpl["$defs"]["checkpoint"]["properties"][k]["maxLength"] = MAX_ANSWER
tpl["properties"]["tab"]["properties"]["order"]["maximum"] = len(TABS)
tpl["$defs"]["subtab"]["properties"]["workOrder"] = WORK_ORDER_DEF
if PHASE == "overview": tpl["$defs"]["subtab"]["properties"]["levels"]["minItems"] = 0  # Overall Flow holds chart-only pages (reference, 0 checkpoints)
tpl["$defs"]["subtab"]["properties"]["modelLevels"] = MODEL_LEVELS_DEF
tpl["$defs"]["example"] = EXAMPLE_DEF
tpl["$defs"]["subtab"]["properties"]["subtab"] = SUBTAB
with open(os.path.join(OUT, "checklist.schema.json"), "w", encoding="utf-8") as fh: json.dump(tpl, fh, indent=2, ensure_ascii=False); fh.write("\n")
for s, p, n in written: print(f"  {s:26} {p:3} subtabs {n:5} checkpoints")
print(f"{len(written)} files · {sum(p for _, p, _ in written)} subtabs · {total} checkpoints · to fix in the HTML later: {dict(report)}")
