import html
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
WS = os.path.join(ROOT, "Workshop")
DATA = os.path.join(WS, "00_checkpoints")
CONVERTED = (
    "02_folders/11_folder-lock",
    "02_folders/10_restructure",
    "02_folders/09_maintenance",
    "02_folders/08_release",
    "02_folders/07_review",
    "02_folders/06_testing",
    "02_folders/05_implementation",
    "02_folders/04_design",
    "02_folders/03_requirements",
    "02_folders/02_agents",
    "02_folders/01_overview",
    "01_overview/02_app-architecture",
    "01_overview/01_overall-flow",
    "03_agents/09_agents-lock",
    "03_agents/08_agents-per-phase",
    "03_agents/07_mistakes-guards",
    "03_agents/06_reviewing-ai-output",
    "03_agents/05_prompting-context",
    "03_agents/04_permissions-sandbox",
    "03_agents/03_rule-files",
    "03_agents/02_tool-selection",
    "03_agents/01_overview",
    "10_maintenance/11_maintenance-gate",
    "10_maintenance/10_retirement",
    "10_maintenance/09_service-review",
    "10_maintenance/08_contract-monitoring",
    "10_maintenance/07_backup-restore",
    "10_maintenance/06_patch-management",
    "10_maintenance/05_support-feedback",
    "10_maintenance/04_incident-management",
    "10_maintenance/03_monitoring",
    "10_maintenance/02_monitor-setup",
    "10_maintenance/01_overview",
    "09_release/11_release-gate",
    "09_release/10_rollout-watch",
    "09_release/09_store-release",
    "09_release/08_release-checklist",
    "09_release/07_rollback-plan",
    "09_release/06_deploy",
    "09_release/05_deployment",
    "09_release/04_env-setup",
    "09_release/03_environments",
    "09_release/02_change-management",
    "09_release/01_overview",
    "08_review/07_review-gate",
    "08_review/06_configuration-audit",
    "08_review/05_merge-approval",
    "08_review/04_security-review",
    "08_review/03_code-review",
    "08_review/02_review-management",
    "08_review/01_overview",
    "07_testing/13_testing-gate",
    "07_testing/12_defects-reporting",
    "07_testing/11_acceptance",
    "07_testing/10_regression-automation",
    "07_testing/09_security-testing",
    "07_testing/08_non-functional",
    "07_testing/07_system-end-to-end",
    "07_testing/06_integration-contract",
    "07_testing/05_unit-component",
    "07_testing/04_test-design",
    "07_testing/03_environments-devices-data",
    "07_testing/02_test-management",
    "07_testing/01_overview",
    "06_implementation/13_build-gate",
    "06_implementation/12_contract-verification",
    "06_implementation/11_secure-build",
    "06_implementation/10_fe-build",
    "06_implementation/09_be-build",
    "06_implementation/08_db-build",
    "06_implementation/07_contract-build",
    "06_implementation/06_build-order",
    "06_implementation/05_coding-review",
    "06_implementation/04_source-branching",
    "06_implementation/03_foundation",
    "06_implementation/02_stack",
    "06_implementation/01_overview",
    "04_requirements/09_handoff-checklist",
    "04_requirements/08_feature-spec",
    "04_requirements/07_test-plan",
    "04_requirements/06_security",
    "04_requirements/05_design-constraints",
    "04_requirements/04_interface",
    "04_requirements/03_non-functional",
    "04_requirements/02_documentation",
    "04_requirements/01_overview",
    "05_design/12_design-gate",
    "05_design/11_observability",
    "05_design/10_deployment",
    "05_design/09_non-functional",
    "05_design/08_integration",
    "05_design/07_security",
    "05_design/06_back-end",
    "05_design/05_database",
    "05_design/03_front-end",
    "05_design/02_system-architecture",
    "05_design/01_overview",
    "05_design/04_contract",
)
START = "<!-- checkpoints:start -->"
END = "<!-- checkpoints:end -->"
KEEP = {"lt", "gt"}

LEVEL_RX = re.compile(r'^<div class="level-box" data-level="([^"]*)" style="([^"]*)">$')
LEVEL_STYLE = "border:2px solid {c};border-radius:14px;padding:.85rem 1rem 1.15rem;margin:0 0 1.5rem;background:{b};"
LEVEL_STYLE_RX = re.compile(r"^border:2px solid (#[0-9A-Fa-f]{6});border-radius:14px;padding:\.85rem 1rem 1\.15rem;margin:0 0 1\.5rem;background:(#[0-9A-Fa-f]{6});$")
DIV_RX = re.compile(r'^<div id="([^"]*)" class="section-divider" style="margin-top:\.25rem;"><span style="color:([^"]*);">(.*)</span></div>$')
NOTE_RX = re.compile(r'^<p class="muted" style="margin:-\.5rem 0 \.85rem;">(.*)</p>$')
CARD_RX = re.compile(r'^<div class="card" style="([^"]*)">$')
CARD_STYLE = "margin-bottom:.6rem;border:2px solid {c};background:#fff;"
CARD_STYLE_RX = re.compile(r"^margin-bottom:\.6rem;border:2px solid (#[0-9A-Fa-f]{6});background:#fff;$")
PILL_RX = re.compile(r'^<div class="pill" style="background:([^;"]*);color:#fff;">(.*)</div>$')
UL = '<ul class="check-list" style="margin-top:.75rem;">'
LI_RX = re.compile(r'^<li><div class="check-icon"></div><div class="check-label"><strong>(\d+\.\d+) (&middot;|·) (.*?)</strong><div class="sub">(.*)</div></div>(?:<div class="check-where">(.*?)</div>)?</li>$')
NUMBERED_RX = re.compile(r"<strong>\d+\.\d+ (?:&middot;|·) ")
ENTITY_RX = re.compile(r"&(#\d+|#x[0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]*);")


def dec(s):
    def one(m):
        n = m.group(1)
        if n in KEEP:
            return m.group(0)
        v = html.unescape(m.group(0))
        return m.group(0) if v == m.group(0) else v
    return ENTITY_RX.sub(one, s)


def enc(s):
    return re.sub(r"&(?!(#\d+|#x[0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]*);)", "&amp;", s)


def split_sub(sub):
    if not sub.endswith(")."):
        return None
    depth = 0
    for i in range(len(sub) - 2, -1, -1):
        ch = sub[i]
        if ch == ")":
            depth += 1
        elif ch == "(":
            depth -= 1
            if depth == 0:
                if i >= 1 and sub[i - 1] == " " and i >= 2:
                    return sub[: i - 1], sub[i + 1: -2]
                return None
    return None


def depth_of(line):
    return len(re.findall(r"<div\b", line)) - len(re.findall(r"</div>", line))


def page_paths(scope):
    base = os.path.join(WS, scope)
    out = []
    for d, _, fs in os.walk(base):
        for f in fs:
            if f.endswith(".html"):
                out.append(os.path.join(d, f))
    return sorted(out)


def region_bounds(lines):
    if START in [l.strip() for l in lines]:
        s = [l.strip() for l in lines].index(START)
        e = [l.strip() for l in lines].index(END)
        return s + 1, e, True
    first = next((i for i, l in enumerate(lines) if l.strip().startswith('<div class="level-box"')), None)
    if first is None:
        return flat_bounds(lines)
    i, last = first, first
    while i < len(lines):
        if not lines[i].strip().startswith('<div class="level-box"'):
            break
        d = 0
        j = i
        while True:
            d += depth_of(lines[j])
            j += 1
            if d == 0:
                break
        last = j
        i = j
        while i < len(lines) and not lines[i].strip():
            i += 1
    return first, last, False


def flat_bounds(lines):
    st = [l.strip() for l in lines]
    sec = next((i for i, l in enumerate(st) if l.startswith("<section")), None)
    end = next((i for i in range(len(st) - 1, -1, -1) if st[i] == "</section>"), None)
    if sec is None or end is None:
        return None
    k = next((i for i in range(sec, end) if st[i] == "<!-- flowcharts:end -->"), sec) + 1
    blocks = []
    while k < end:
        if not st[k]:
            k += 1
            continue
        d, j = 0, k
        while True:
            d += depth_of(lines[j])
            j += 1
            if d <= 0 or j >= end:
                break
        blocks.append((k, j, any(NUMBERED_RX.search(x) for x in lines[k:j])))
        k = j
    hit = [b for b in blocks if b[2]]
    if not hit:
        return None
    return hit[0][0], hit[-1][1], False


def parse_checkpoint(line):
    lm = LI_RX.match(line.strip())
    if not lm:
        return None
    cid, title, sub = lm.group(1), dec(lm.group(3)), dec(lm.group(4))
    sp = split_sub(sub)
    c = {"id": cid, "title": title, "condition": sp[0], "citation": sp[1]} if sp else {"id": cid, "title": title, "text": sub}
    if lm.group(2) == "·":
        c["separator"] = "·"
    if lm.group(5) is not None:
        c["where"] = dec(lm.group(5))
    return c


def render_checkpoint(c):
    if "html" in c:
        return enc(c["html"])
    sub = c["text"] if "text" in c else f'{c["condition"]} ({c["citation"]}).'
    where = f'<div class="check-where">{enc(c["where"])}</div>' if "where" in c else ""
    return f'<li><div class="check-icon"></div><div class="check-label"><strong>{c["id"]} {c.get("separator", "&middot;")} {enc(c["title"])}</strong><div class="sub">{enc(sub)}</div></div>{where}</li>'


def parse_flat(region):
    items = []
    for line in region:
        c = parse_checkpoint(line)
        if c:
            if not items or "checkpoints" not in items[-1]:
                items.append({"checkpoints": []})
            items[-1]["checkpoints"].append(c)
        else:
            if not items or "html" not in items[-1]:
                items.append({"html": []})
            items[-1]["html"].append(dec(line.strip()))
    return items


def render_flat(items):
    out = []
    for it in items:
        if "html" in it:
            out.extend(enc(x) for x in it["html"])
        else:
            out.extend(render_checkpoint(c) for c in it["checkpoints"])
    return out


def render_doc(d):
    return render_flat(d["items"]) if "items" in d else render(d["levels"])


def checkpoint_lists(d):
    if "items" in d:
        return [it["checkpoints"] for it in d["items"] if "checkpoints" in it]
    return [it["group"]["checkpoints"] for lv in d["levels"] for it in lv["items"] if "group" in it]


def parse_card(block):
    m = CARD_RX.match(block[0].strip())
    p = PILL_RX.match(block[1].strip()) if len(block) > 1 else None
    if not m or not p:
        return None
    g = {"title": dec(p.group(2)), "color": p.group(1)}
    cm = CARD_STYLE_RX.match(m.group(1))
    if not cm or cm.group(1) != p.group(1):
        g["cardStyle"] = m.group(1)
    rest = block[2:-1]
    if block[-1].strip() != "</div>":
        return None
    if UL not in [r.strip() for r in rest]:
        return None
    u = [r.strip() for r in rest].index(UL)
    v = len(rest) - 1 - [r.strip() for r in rest][::-1].index("</ul>")
    before, items, after = rest[:u], rest[u + 1:v], rest[v + 1:]
    if before:
        g["before"] = [dec(x.strip()) for x in before]
    cps = []
    for it in items:
        cps.append(parse_checkpoint(it) or {"html": dec(it.strip())})
    g["checkpoints"] = cps
    if after:
        g["after"] = [dec(x.strip()) for x in after]
    return g


def parse_level(block):
    m = LEVEL_RX.match(block[0].strip())
    dv = DIV_RX.match(block[1].strip())
    if not m or not dv or block[-1].strip() != "</div>":
        return None
    lv = {"level": m.group(1), "anchor": dv.group(1), "title": dec(dv.group(3)), "color": dv.group(2)}
    sm = LEVEL_STYLE_RX.match(m.group(2))
    if sm and sm.group(1) == dv.group(2):
        lv["background"] = sm.group(2)
    else:
        lv["levelStyle"] = m.group(2)
    body = block[2:-1]
    k = 0
    if body and NOTE_RX.match(body[0].strip()):
        lv["note"] = dec(NOTE_RX.match(body[0].strip()).group(1))
        k = 1
    items = []
    while k < len(body):
        line = body[k].strip()
        if not line:
            k += 1
            continue
        d, j = 0, k
        while True:
            d += depth_of(body[j])
            j += 1
            if d <= 0 or j >= len(body):
                break
        chunk = body[k:j]
        g = parse_card(chunk) if CARD_RX.match(line) else None
        if g:
            items.append({"group": g})
        else:
            items.append({"html": [dec(x.strip()) for x in chunk]})
        k = j
    lv["items"] = items
    return lv


def render(levels):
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


def norm(lines):
    return re.sub(r"\s+", " ", html.unescape("\n".join(l.strip() for l in lines))).strip()


def data_path(page):
    rel = os.path.relpath(page, WS)
    return os.path.join(DATA, rel[:-5] + ".json")


def extract(scope):
    n = 0
    for p in page_paths(scope):
        lines = open(p, encoding="utf-8").read().split("\n")
        b = region_bounds(lines)
        if not b or b[2]:
            continue
        s, e, _ = b
        region = [l for l in lines[s:e] if l.strip()]
        if not any(l.strip().startswith('<div class="level-box"') for l in lines):
            items = parse_flat(region)
            new = render_flat(items)
            doc = {"page": "", "layout": "flat", "items": items}
        else:
            doc = None
        levels, k = [], 0
        while doc is None and k < len(region):
            d, j = 0, k
            while True:
                d += depth_of(region[j])
                j += 1
                if d <= 0:
                    break
            lv = parse_level(region[k:j])
            if not lv:
                sys.exit(f"cannot read level at {os.path.relpath(p, ROOT)} line {k}: {region[k][:120]}")
            levels.append(lv)
            k = j
        if doc is None:
            doc = {"page": "", "levels": levels}
            new = render(levels)
        if norm(region) != norm(new):
            sys.exit(f"text differs after rebuild: {os.path.relpath(p, ROOT)}")
        dp = data_path(p)
        os.makedirs(os.path.dirname(dp), exist_ok=True)
        rel = os.path.relpath(p, WS).replace(os.sep, "/")
        with open(dp, "w", encoding="utf-8") as f:
            doc["page"] = rel
            json.dump(dict(sorted(doc.items(), key=lambda kv: ["page", "layout", "levels", "items"].index(kv[0]))), f, ensure_ascii=False, indent=1)
            f.write("\n")
        lines = lines[:s] + [START] + new + [END] + lines[e:]
        open(p, "w", encoding="utf-8").write("\n".join(lines))
        n += 1
    print(f"extracted {n} pages from {scope}; add {scope!r} to CONVERTED")


def schema_check():
    import jsonschema
    sc = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "checkpoint-page.schema.json"), encoding="utf-8"))
    v = jsonschema.Draft202012Validator(sc)
    out = []
    for d, _, fs in os.walk(DATA):
        for f in sorted(fs):
            p = os.path.join(d, f)
            rel = os.path.relpath(p, ROOT)
            if not f.endswith(".json"):
                out.append(f"{rel}: only page JSON files belong here")
                continue
            doc = json.load(open(p, encoding="utf-8"))
            for e in v.iter_errors(doc):
                out.append(f"{rel}: {e.message[:160]}")
            page = os.path.relpath(p, DATA)[:-5].replace(os.sep, "/") + ".html"
            if doc.get("page") != page:
                out.append(f"{rel}: page field is {doc.get('page')!r}, its path says {page!r}")
            if not os.path.exists(os.path.join(WS, page)):
                out.append(f"{rel}: no page {page}")
    return out


def marker_problems(p, lines):
    st = [l.strip() for l in lines]
    rel = os.path.relpath(p, ROOT)
    if st.count(START) != 1 or st.count(END) != 1 or st.index(START) > st.index(END):
        return [f"{rel}: needs exactly 1 {START} before 1 {END}"]
    s, e = st.index(START), st.index(END)
    outside = [i + 1 for i, l in enumerate(st) if (i < s or i > e) and (NUMBERED_RX.search(l) or 'class="level-box"' in l)]
    return [f"{rel}: checkpoint or level outside the markers, line {outside[0]}"] if outside else []


def converted_problems():
    out = []
    for tab in CONVERTED:
        for p in page_paths(tab):
            if not os.path.exists(data_path(p)) and NUMBERED_RX.search(open(p, encoding="utf-8").read()):
                out.append(f"{os.path.relpath(p, ROOT)}: tab {tab} is converted but this page has no JSON")
    for d, _, fs in os.walk(DATA):
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), DATA).replace(os.sep, "/")
            if not any(rel.startswith(t + "/") for t in CONVERTED):
                out.append(f"Workshop/00_checkpoints/{rel}: its tab is not in CONVERTED")
    return out


def build(scope, check_only=False):
    bad, n = schema_check() + converted_problems(), 0
    if bad:
        for x in bad:
            print(x)
        print(f"schema: {len(bad)} problems")
        return 1
    for p in page_paths(scope):
        dp = data_path(p)
        lines = open(p, encoding="utf-8").read().split("\n")
        has_marks = any(l.strip() in (START, END) for l in lines)
        if not os.path.exists(dp):
            if has_marks:
                bad.append(os.path.relpath(p, ROOT) + " has checkpoints markers but no JSON")
            continue
        d = json.load(open(dp, encoding="utf-8"))
        mp = marker_problems(p, lines)
        if mp:
            bad.extend(mp)
            continue
        b = region_bounds(lines)
        s, e, _ = b
        new = render_doc(d)
        if lines[s:e] != new:
            if check_only:
                bad.append(os.path.relpath(p, ROOT) + " differs from its JSON")
            else:
                open(p, "w", encoding="utf-8").write("\n".join(lines[:s] + new + lines[e:]))
        n += 1
    for x in bad:
        print(x)
    print(f"{'checked' if check_only else 'built'} {n} pages · {len(bad)} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    scope = sys.argv[2] if len(sys.argv) > 2 else "."
    if cmd == "extract":
        extract(scope)
    elif cmd == "build":
        sys.exit(build(scope))
    else:
        sys.exit(build(scope, check_only=True))
