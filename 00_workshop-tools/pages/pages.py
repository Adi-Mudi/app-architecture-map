"""Workshop pages are JSON files: <NN_workshop-kind>/<NN_phase>/<NN_tab>/<NN_page>.json (01_workshop-shared, 02_workshop-fullstack or 04_workshop-quant), one per page, listed in the menu of its workshop (workshops.json at the root lists the workshops and their menus).
index.html reads a page file and draws it with render.js; the tools here draw the same page with html_of().
  python3 00_workshop-tools/pages/pages.py check            schema, menu = files, same drawing in Python and render.js
  python3 00_workshop-tools/pages/pages.py render <page>    print the drawn page"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
WS = os.path.join(ROOT, "02_workshop-fullstack")
WORKSHOPS = ["01_workshop-shared", "02_workshop-fullstack", "04_workshop-quant"]
HERE = os.path.dirname(os.path.abspath(__file__))
WORKSHOPS_FILE = os.path.join(ROOT, "workshops.json")
START = "<!-- checkpoints:start -->"
END = "<!-- checkpoints:end -->"
FONTS = "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap"
EMBED = '<script>if(window.parent!==window)document.documentElement.classList.add("workshop-embedded");</script>'
LEVEL_STYLE = "border:2px solid {c};border-radius:14px;padding:.85rem 1rem 1.15rem;margin:0 0 1.5rem;background:{b};"
CARD_STYLE = "margin-bottom:.6rem;border:2px solid {c};background:#fff;"
UL = '<ul class="check-list" style="margin-top:.75rem;">'
NUMBERED_RX = re.compile(r"<strong>\d+\.\d+ (?:&middot;|·) ")
MARKETS = ("equities", "futures", "options", "crypto", "fx")
MARKET_RX = re.compile(r"^If the strategy trades (" + "|".join(MARKETS) + r"): ")
PHASE_RX = re.compile(r"^(0[1-9]|1[0-2])_")


def enc(s):
    return re.sub(r"&(?!(#\d+|#x[0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]*);)", "&amp;", s)


def render_checkpoint(c):
    if "html" in c:
        return enc(c["html"])
    sub = c["text"] if "text" in c else f'{c["condition"]} ({c["citation"]}).'
    where = f'<div class="check-where">{enc(c["where"])}</div>' if "where" in c else ""
    return f'<li><div class="check-icon"></div><div class="check-label"><strong>{c["id"]} {c.get("separator", "&middot;")} {enc(c["title"])}</strong><div class="sub">{enc(sub)}</div></div>{where}</li>'


def render_flat(items):
    out = []
    for it in items:
        if "html" in it:
            out.extend(enc(x) for x in it["html"])
        else:
            out.extend(render_checkpoint(c) for c in it["checkpoints"])
    return out


def render_levels(levels):
    out = []
    for lv in levels:
        style = lv.get("levelStyle") or LEVEL_STYLE.format(c=lv["color"], b=lv["background"])
        out.append(f'<div class="level-box" data-level="{lv["level"]}" style="{style}">')
        out.append(f'<div id="{lv["anchor"]}" class="section-divider" style="margin-top:.25rem;"><span style="color:{lv["color"]};">{enc(lv["title"])}</span></div>')
        if "note" in lv:
            out.append(f'<p class="muted" style="margin:-.5rem 0 .85rem;">{enc(lv["note"])}</p>')
        for it in lv["items"]:
            if "html" in it:
                out.extend(enc(x) for x in it["html"])
                continue
            g = it["group"]
            out.append(f'<div class="card" style="{g.get("cardStyle") or CARD_STYLE.format(c=g["color"])}">')
            out.append(f'<div class="pill" style="background:{g["color"]};color:#fff;">{enc(g["title"])}</div>')
            out.extend(enc(x) for x in g.get("before", []))
            out.append(UL)
            out.extend(render_checkpoint(c) for c in g["checkpoints"])
            out.append("</ul>")
            out.extend(enc(x) for x in g.get("after", []))
            out.append("</div>")
        out.append("</div>")
    return out


def render_checkpoints(d):
    if "items" in d:
        return render_flat(d["items"])
    if "levels" in d:
        return render_levels(d["levels"])
    return []


def body_lines(d):
    if "body" in d:
        return list(d["body"])
    return d["before"] + [START] + render_checkpoints(d) + [END] + d["after"]


def render_html(d):
    up = "../" * (d["page"].count("/") + 1)
    head = [f'<!doctype html><html data-theme="light"><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{d["title"]}</title>',
            f'<link rel="stylesheet" href="{FONTS}">',
            f'<link rel="stylesheet" href="{up}workshop.css">']
    if d.get("flowchartScript"):
        head.append(f'<script src="{up}flowcharts.js"></script>')
    return "\n".join(head + ["</head>", "<body>", EMBED] + body_lines(d) + ["</body>", "</html>", ""])


def checkpoint_lists(d):
    if "items" in d:
        return [it["checkpoints"] for it in d["items"] if "checkpoints" in it]
    return [it["group"]["checkpoints"] for lv in d.get("levels", []) for it in lv["items"] if "group" in it]


def full(path):
    return path if os.path.isabs(path) else os.path.join(ROOT, path)


def load(path):
    with open(full(path), encoding="utf-8") as f:
        return json.load(f)


def html_of(path):
    return render_html(load(path))


def dump(d):
    keys = ["page", "title", "flowchartScript", "before", "layout", "levels", "items", "after", "body"]
    return json.dumps({k: d[k] for k in keys if k in d}, ensure_ascii=False, indent=1) + "\n"


def save_html(path, text):
    d = load(path)
    head, sep, rest = text.partition("<body>\n" + EMBED + "\n")
    if not sep or not rest.endswith("</body>\n</html>\n"):
        raise ValueError(f"{path}: not a drawn page")
    lines = rest[: -len("</body>\n</html>\n")].split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    st = [l.strip() for l in lines]
    if "body" in d:
        if START in st:
            raise ValueError(f"{path}: a page without checkpoints got a checkpoint section")
        d["body"] = lines
    else:
        s, e = st.index(START), st.index(END)
        if lines[s + 1:e] != render_checkpoints(d):
            raise ValueError(f"{path}: checkpoints changed in the drawing; edit them in the JSON")
        d["before"], d["after"] = lines[:s], lines[e + 1:]
    m = re.search(r"<title>(.*?)</title>", head)
    d["title"] = m.group(1)
    with open(full(path), "w", encoding="utf-8") as f:
        f.write(dump(d))


def workshops(ready_only=True):
    with open(WORKSHOPS_FILE, encoding="utf-8") as f:
        ws = json.load(f)["workshops"]
    if ready_only:
        ws = [w for w in ws if w["status"] == "ready" and os.path.isfile(os.path.join(ROOT, w["menu"]))]
    return ws


def menu(ws="fullstack"):
    w = [x for x in workshops() if x["id"] == ws][0]
    with open(os.path.join(ROOT, w["menu"]), encoding="utf-8") as f:
        return json.load(f)


def tab_pages(tab):
    out = []
    for e in tab["pages"]:
        if len(e) == 3:
            out += [(f'{tab["dir"]}/{e[0]}{f}', f"{e[1]} · {lab}") for f, lab in e[2]]
        else:
            out.append((f'{tab["dir"]}/{e[0]}', e[1]))
    return out


def menu_pages(ws=None):
    out = []
    for w in workshops():
        if ws and w["id"] != ws:
            continue
        m = menu(w["id"])
        for p in m["primary"]:
            for t in m["tabs"][p["id"]]:
                out += [x for x, _ in tab_pages(t)]
    return list(dict.fromkeys(out))


def page_files(scope=""):
    out = []
    for w in WORKSHOPS:
        base = os.path.join(ROOT, w)
        if not os.path.isdir(base):
            continue
        for top in sorted(os.listdir(base)):
            if not PHASE_RX.match(top):
                continue
            for d, _, fs in os.walk(os.path.join(base, top)):
                out += [os.path.join(d, f) for f in fs]
    out = sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in out)
    return [p for p in out if p.split("/", 1)[1].startswith(scope)]


def problems():
    import jsonschema
    with open(os.path.join(HERE, "page.schema.json"), encoding="utf-8") as f:
        v = jsonschema.Draft202012Validator(json.load(f))
    out = []
    files = page_files()
    for p in files:
        if not p.endswith(".json"):
            out.append(f"{p}: only page JSON files belong in the phase folders")
            continue
        d = load(p)
        out += [f"{p}: {e.message[:160]}" for e in v.iter_errors(d)]
        if d.get("page") != p.split("/", 1)[1]:
            out.append(f"{p}: page field is {d.get('page')!r}")
        if "body" in d and any(NUMBERED_RX.search(x) for x in d["body"]):
            out.append(f"{p}: numbered checkpoints belong in levels or items, not in body")
        for k in ("before", "after"):
            if any(NUMBERED_RX.search(x) or 'class="level-box"' in x for x in d.get(k, [])):
                out.append(f"{p}: numbered checkpoint or level in {k}; it belongs in levels or items")
    for w in workshops(ready_only=False):
        if w["status"] == "ready" and not os.path.isfile(os.path.join(ROOT, w["menu"])):
            out.append(f"workshops.json: {w['id']} is ready but {w['menu']} does not exist")
    listed = menu_pages()
    for x in sorted(set(listed) - set(files)):
        out.append(f"a workshop menu lists {x}, which does not exist")
    for x in sorted(set(f for f in files if f.endswith(".json")) - set(listed)):
        out.append(f"{x}: not listed in any workshop menu")
    for w in workshops():
        own = set(menu_pages(w["id"]))
        for p in menu(w["id"])["primary"]:
            if p["path"] not in own:
                out.append(f"{w['menu']}: primary {p['id']} starts at {p['path']}, which no tab lists")
        folder = w["menu"].split("/")[0] + "/"
        for x in sorted(f for f in files if f.startswith(folder) and f.endswith(".json") and f not in own):
            out.append(f"{x}: not listed in {w['menu']}")
    for p in files:
        if not (p.startswith("04_workshop-quant/") and p.endswith(".json")):
            continue
        for cl in checkpoint_lists(load(p)):
            for c in cl:
                m = MARKET_RX.match(c.get("condition", ""))
                if c.get("condition", "").startswith("If the strategy trades ") and not m:
                    out.append(f"{p} {c.get('id')}: a market condition reads 'If the strategy trades <{'|'.join(MARKETS)}>: ...'")
    for p in files:
        if not p.endswith(".json"):
            continue
        d = load(p)
        if isinstance(d, dict) and "flow-frame" in "".join(d.get("before", [])) and not d.get("flowchartScript"):
            out.append(f"{p}: shows a flowchart but has no \"flowchartScript\": true, so the frame stays 240px high")
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "rename"))
    import rename_label
    out += rename_label.leftovers()
    return out


def same_in_browser(files):
    js = ("const r=require(process.argv[1]),fs=require('fs');const out={};"
          "for(const p of JSON.parse(fs.readFileSync(0,'utf8')))out[p]=r.renderHtml(JSON.parse(fs.readFileSync(p,'utf8')));"
          "process.stdout.write(JSON.stringify(out));")
    try:
        res = subprocess.run(["node", "-e", js, os.path.join(ROOT, "render.js")], input=json.dumps(files), capture_output=True, text=True, cwd=ROOT, check=True)
    except FileNotFoundError:
        return ["node not found: render.js was not compared"]
    got = json.loads(res.stdout)
    return [f"{p}: render.js draws this page differently" for p in files if got.get(p) != html_of(p)]


def check():
    bad = problems()
    files = [p for p in page_files() if p.endswith(".json")]
    if not bad:
        bad = same_in_browser(files)
    for x in bad:
        print(x)
    n = sum(len(c) for p in files for c in checkpoint_lists(load(p)))
    print(f"checked {len(files)} pages · {n} checkpoints · {len(bad)} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "render":
        sys.stdout.write(html_of(sys.argv[2]))
    else:
        sys.exit(check())
