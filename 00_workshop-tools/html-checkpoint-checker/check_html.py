"""HTML checkpoint checker for the Architecture Flow workshop (report only, changes nothing).

Checks every page (01_workshop-shared/, 02_workshop-fullstack/ and 04_workshop-quant/, phases 01_… – 10_…, one JSON file each, drawn as index.html shows it) against the checkpoint rules in AGENTS.md and writes a JSON report:
  python3 00_workshop-tools/html-checkpoint-checker/check_html.py            -> .IDE_Plans/workshop-check/YYYY-MM-DD-report.json
  python3 00_workshop-tools/html-checkpoint-checker/check_html.py --phase 05_design
Exit code 1 when any error is found (for use in a pipeline later).

Rules (id · severity · what it checks):
  ID-FORMAT      error    checkpoint IDs are decimal group.item (no letter prefixes such as C1.1, BE2.3, FET.4)
  ID-SEQUENCE    error    IDs start at 1.1, item +1 inside a group, group +1 to the next group, no duplicates
  UNNUMBERED     error    a checklist item has no checkpoint ID (old content not yet converted)
  TITLE-CASE     error    titles are UPPER-CASE
  TITLE-COMMAND  warning  titles state a fact, not a command (COMMIT THE LOCK FILE -> LOCK FILE COMMITTED)
  CITATION       error    every checkpoint ends with a named standard in brackets
  VAGUE-WORD     error    no banned vague word in the pass condition
  STACK-NAME     warning  a non-fixed product is named without "Example" (fixed: Flutter, Stitch, DrawDB, Liquibase)
  NO-GROUP       warning  a checkpoint sits outside a level or group heading
  PAGE-SHAPE     error    page links workshop.css, has no <style> in <head>, no nav or header
  SHELL-MATCH    error    every page is in a workshop menu (workshops.json) and every menu page exists
  DOC-FORMAT     error    no document file format named (.md); name the record and its folder (exception: platform files such as README.md, CHANGELOG.md; record files are .json)
  RECORD-FORMAT  error    a record in docs/, design/, contracts/ or observability/ is named with its file type (Example: docs/build/build-plan.json)
  KIT-PATH       error    the copy-ready tools/workshop-kit/ folder never names this repository, and every file + subtab + ID reference exists inside it
  FOLDER-PATH    error    every folder path named in a checkpoint, at every depth, is in the strict folder lists (Folders tab)
  HTML-JSON      error    JSON checkpoint counts equal the HTML counts (Folders + every phase with a json/ folder)
  KIT-VERSION    error    every kit file carries the version in version.js
  WORK-ORDER     error    every primary-tab start page and the first page of every multi-page tab carries a "Where to start"
                          work-order card: steps 1..n, every tab / subtab of its scope covered, each exit gate ID = the last
                          checkpoint ID of its page, no vague word (ETVX entry-task-verification-exit · ISO/IEC/IEEE 24774)
  GLANCE-RANGE   error    every "N Name (a–b)" range in an "At a glance" box equals the first and last checkpoint ID of group N
"""
import os, re, sys, json, glob, html, datetime, collections
TOOL = os.path.dirname(os.path.abspath(__file__))
WS = os.path.join(os.path.dirname(os.path.dirname(TOOL)), "02_workshop-fullstack"); ROOT = os.path.dirname(WS)
WSS = [os.path.join(ROOT, w) for w in ("01_workshop-shared", "02_workshop-fullstack", "04_workshop-quant")]
sys.path.insert(0, os.path.join(os.path.dirname(TOOL), "pages"))
from pages import html_of, menu, menu_pages, tab_pages, workshops
def page_text(p):
    p = p if os.path.isabs(p) else os.path.join(ROOT, p)
    return html_of(p) if p.endswith(".json") else open(p, encoding="utf-8").read()

VAGUE = r"appropriate|adequate|proper|properly|sufficient|reasonable|as needed|where possible|robust|good|clean|fast|small|large|high|low|many|few|some|regular|regularly|periodic|periodically|timely|minimal|relevant|enough|consider"
COMMAND = r"ADD|USE|CREATE|WRITE|COMMIT|RUN|SET|DEFINE|CHOOSE|SELECT|ENSURE|MAKE|CHECK|KEEP|AVOID|DO|DON'T|NEVER|ALWAYS|PUT|BUILD|DOCUMENT|RECORD|REVIEW|TEST|VERIFY|PLAN|LIST|NAME|MAP|STORE|SEND|LOG|APPLY|FOLLOW|IMPLEMENT|INSTALL|CONFIGURE|DEPLOY|PIN|LOCK|FREEZE|SIGN|TAG|AGREE|ASSIGN|AUDIT|ADOPT|DECIDE|PICK|START|STOP|PREFER|REQUIRE|INCLUDE|EXCLUDE|REMOVE|DELETE|UPDATE|MOVE|SPLIT|MERGE|LINK|CAPTURE|TRACK|MEASURE|MONITOR|ALERT|ENFORCE|BLOCK|ALLOW|DENY|PROTECT|ENCRYPT|ROTATE|SCAN|PATCH|BACK UP|RESTORE|PROVE"
PLATFORM_MD = {"README.md", "CHANGELOG.md", "AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md", "SUPPORT.md", "GOVERNANCE.md", "MAINTAINERS.md", "pull_request_template.md"}
STACK = ["PostgreSQL", "Postgres", "MySQL", "MariaDB", "SQLite", "MongoDB", "Oracle", "SQL Server", "Redis", "Memcached", "Kafka", "RabbitMQ", "NATS",
         "Node.js", "Express", "NestJS", "Django", "FastAPI", "Flask", "Spring", "Rails", "Laravel", "ASP.NET", "Rust ", "Prisma", "TypeORM", "Sequelize",
         "Hibernate", "SQLAlchemy", "Flyway", "Alembic", "Jest", "Mocha", "Cypress", "Playwright", "Selenium", "pytest", "JUnit", "ESLint", "Prettier",
         "Kubernetes", "Docker", "Terraform", "AWS", "Azure", "GCP", "Firebase", "Supabase", "Vercel", "Heroku", "Copilot"]
CP = re.compile(r'<li\b[^>]*>(?:(?!</li>).)*?<div class="check-label">\s*<strong>(.*?)</strong>(.*?)</li>', re.S)
ID = re.compile(r'^((?:[A-Z]{1,6}[0-9]*\.?)?[0-9]+(?:\.[0-9]+)?|[A-Z]{1,6}\.[0-9]+) (?:&middot;|·) (.*)$', re.S)
HEAD = re.compile(r'class="section-divider[^"]*"[^>]*>\s*<span[^>]*>(?:Level |[A-Z]+ L)?[0-9]+ (?:—|&middot;|·) |<div class="pill"[^>]*>\s*[0-9]+ (?:&middot;|·) ', re.S)

def raw(x): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()
def txt(x): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).replace(" .", ".").replace(" ,", ",").strip()
def cite(sub):
    t = sub.rstrip().rstrip(".")
    if not t.endswith(")"): return sub, ""
    d = 0
    for i in range(len(t) - 1, -1, -1):
        if t[i] == ")": d += 1
        elif t[i] == "(":
            d -= 1
            if d == 0: return t[:i].rstrip(), t[i+1:-1]
    return sub, ""

findings = []
def add(rule, sev, page, where, text):
    findings.append({"rule": rule, "severity": sev, "page": page, "at": where, "text": text[:220]})

def sections(t):
    parts = re.split(r'(?=<section\b)', t)
    return [p[:p.find("</section>")] for p in parts if p.startswith("<section")] or [t]

def check_page(path):
    rel = os.path.relpath(path, ROOT); t = page_text(path)
    head = t[:t.find("</head>")] if "</head>" in t else ""
    single = bool(re.match(r"02_workshop-fullstack/(08_review|09_release|10_maintenance)/[a-z]+\.html$", rel))
    if "workshop.css" not in t and not single: add("PAGE-SHAPE", "error", rel, "head", "workshop.css not linked")
    if "<style" in head and not single: add("PAGE-SHAPE", "error", rel, "head", "<style> in <head>")
    if not single and re.search(r"<nav\b|class=\"site-header\"", t): add("PAGE-SHAPE", "error", rel, "body", "page carries its own nav or header")
    n = 0
    for si, sec in enumerate(sections(t)):
        sid = (re.search(r'<section id="([^"]+)"', sec) or [None, ""])[1]
        heads = [m.start() for m in HEAD.finditer(sec)]
        prev = None; seen = set()
        for m in CP.finditer(sec):
            strong, rest = m.group(1), m.group(2)
            if 'class="check-icon"' not in m.group(0): continue   # no checkbox = reference row, not a checkpoint
            at = (sid + " " if single else "")
            idm = ID.match(raw(strong)) if not strong.startswith("<") else None
            if not idm:
                add("UNNUMBERED", "error", rel, at.strip() or "-", raw(strong)); continue
            cid, title = idm.group(1), idm.group(2).strip()
            if re.fullmatch(r"[0-9]+", cid): continue   # numbered reference list, not a checkpoint
            n += 1
            at += cid
            sub = txt(rest.split('<div class="sub">', 1)[1].split('<div class="check-where">')[0]) if '<div class="sub">' in rest else ""
            cond, c = cite(sub)
            if not re.fullmatch(r"[0-9]+\.[0-9]+", cid):
                add("ID-FORMAT", "error", rel, at, cid + " · " + title)
            else:
                g, i = map(int, cid.split("."))
                if cid in seen: add("ID-SEQUENCE", "error", rel, at, "duplicate ID")
                ok = (prev is None and (g, i) == (1, 1)) or (prev and ((g == prev[0] and i == prev[1] + 1) or (g == prev[0] + 1 and i == 1)))
                if not ok: add("ID-SEQUENCE", "error", rel, at, f"after {prev[0]}.{prev[1]}" if prev else "first ID is not 1.1")
                prev = (g, i); seen.add(cid)
            tcheck = raw(re.sub(r"<code>.*?</code>", " ", strong, flags=re.S))
            tcheck = re.sub(r"[‘'“\"][^’'”\"]{1,30}[’'”\"]|\b[A-Z]{2,}s\b|\bvs\.?\b|\b[0-9]+(?:\.[0-9]+)?\s?(?:ms|s|dp|px|KB|MB|GB|kB|h|d)\b|\be\.g\.", " ", tcheck)
            if re.search(r"[a-z]", tcheck): add("TITLE-CASE", "error", rel, at, title)
            if re.match(r"(?:" + COMMAND + r") (?:THE|A|AN|ALL|EVERY|EACH|YOUR|ANY|NO|ONE|ONLY|IT|THEM)\b", title.upper()): add("TITLE-COMMAND", "warning", rel, at, title)
            if not c: add("CITATION", "error", rel, at, sub[-120:] or title)
            for md in re.findall(r"[\w\[\]{}<>*.\-/]*\.md\b", title + " " + sub):
                if md.split("/")[-1] not in PLATFORM_MD: add("DOC-FORMAT", "error", rel, at, md)
            cond_v = re.sub(r"\b(?:high|low|medium)-(?:risk|severity|priority|impact|traffic|cardinality|volume|level)\b|\bfail[- ]fast\b|\bClean/Hex\b|\bClean Architecture\b", " ", cond, flags=re.I)
            cond_v = re.sub(r"\b(?:" + VAGUE + r")\b(?=\s*\([^)]*[0-9])", " ", cond_v, flags=re.I)   # defined with a number right after
            cond_v = re.sub(r"[“\"‘'][^”\"’']{1,40}[”\"’']", " ", cond_v)                                   # quoted words describe the rule itself
            cond_v = re.sub(r"\bhigh availability\b|\b(?:" + VAGUE + r")\b(?=\s*(?:≤|≥|<|>|=)\s*[0-9])", " ", cond_v, flags=re.I)
            # defined terms are not vague: hyphenated compounds, named classes in capitals, severity / risk wording, fixed technical terms
            cond_v = re.sub(r"\b(?:" + VAGUE + r")-[A-Za-z]|[A-Za-z]-(?:" + VAGUE + r")\b", " ", cond_v, flags=re.I)
            cond_v = re.sub(r"(?<=[a-z,;(=·] )(?:High|Low|Medium|Large|Small)\b|(?<=[a-z,;(=·]  )(?:High|Low)\b|^(?:High|Low)\b(?= (?:=|risk|tasks|suppliers|and))", " ", cond_v)
            cond_v = re.sub(r"\b(?:High|Low|Medium|Normal)\b(?=\s*(?:=|[0-9]|risk|·|;|,|\)))|(?<=\()(?:High|Low|Medium)\b", " ", cond_v)   # risk / severity class names
            cond_v = re.sub(r"\b(?:critical|medium)(?:,| or| and)\s+high\b|\bhigh\s+(?:or|and)\s+critical\b|\bhigh\s+(?:findings?|alerts?|advisories|vulnerabilit\w+)\b|\b(?:rated|severity)\s+high\b|\blow at the next\b|\bnew high\b|\bhigh risk\b", " ", cond_v, flags=re.I)
            cond_v = re.sub(r"\bregular expressions?\b|\bhigh contrast\b|\bgood thresholds\b|\bestimable, small\b|\(\s*[A-Za-z]+\s*\)", " ", cond_v, flags=re.I)
            # named terms from standards and the trade, not vague words
            TERMS = [r"good (?:events?|requests?)", r"good\s*/\s*total", r"(?:counted|counts?) as good", r"large text", r"3:1 large", r"too large",
                     r"large screens?", r"small\s*/\s*medium\s*/\s*large", r"sp (?:Regular|Bold|Semi-bold)", r"\bRegular\b(?= [0-9])",
                     r"many (?:Orders|end|side|Y|X)\b", r"have many", r"how many", r"many→", r"[“\"]many[”\"]", r"full or minimal",
                     r"(?:is|are) not enough", r"alone (?:is|are) not enough", r"enough to replay", r"no forced periodic", r"fails? fast", r"fast unsalted",
                     r"0 high and 0 medium", r"critical\s*/\s*high", r"HIGH\s*/\s*CRITICAL", r"\bhigh [0-9]+\b", r"high\s*/\s*medium\s*/\s*low",
                     r"minimal(?:,| or| and) (?:container|distroless|pinned)", r"minimal(?: term list| user roles| ERD| model)", r"cleans? up", r"clean checkout", r"clean-up", r"does not clean"]
            cond_v = re.sub("|".join(TERMS), " ", cond_v, flags=re.I)
            if re.search(r"vague words?|judgment word|quality word|banned|unbounded", cond, re.I): cond_v = ""
            for w in sorted(set(x.lower() for x in re.findall(r"\b(?:" + VAGUE + r")\b", cond_v, re.I))):
                add("VAGUE-WORD", "error", rel, at, f"'{w}' in: {cond}")
            if not re.search(r"example|e\.g\.", cond, re.I):
                for s in STACK:
                    if re.search(r"(?<![A-Za-z])" + re.escape(s.strip()) + r"(?![A-Za-z])", cond.replace("JUnit XML", "")): add("STACK-NAME", "warning", rel, at, f"{s.strip()} in: {cond}")
            if heads and m.start() < heads[0]: add("NO-GROUP", "warning", rel, at, "checkpoint before the first level or group heading")
    return n

def shell_pages():
    return set(menu_pages())

def kit_folder(jf):
    phase, tab = os.path.basename(os.path.dirname(jf)), os.path.basename(jf)[:-5]
    return next((os.path.relpath(os.path.join(w, phase, tab), ROOT) for w in WSS if os.path.isdir(os.path.join(w, phase, tab))), os.path.relpath(os.path.join(WS, phase, tab), ROOT))

def check_kit():
    """KIT-PATH: the kit is copied alone into other projects, so no file may name this repository, and every file + subtab must exist in the kit."""
    KIT = os.path.join(WS, "..", "00_other-repo-tools", "fullstack", "tools", "workshop-kit"); refs = []; have = set()
    if not os.path.isdir(KIT): return
    def walk(x, f, own):
        if isinstance(x, list):
            for v in x: walk(v, f, own)
        elif isinstance(x, dict):
            if "file" in x and "subtab" in x: refs.append((f, x["file"], x["subtab"], x.get("id") or x.get("exitGate")))
            elif "subtab" in x and "levels" in x:
                have.add((own, x["subtab"], None)); have.update((own, x["subtab"], c["id"]) for L in x["levels"] for G in L["groups"] for c in G["checkpoints"])
            if isinstance(x.get("startHere"), str): refs.append((f, *x["startHere"].split("#"), None))
            for v in x.values(): walk(v, f, own)
    for f in sorted(glob.glob(os.path.join(KIT, "**", "*"), recursive=True)):
        if not os.path.isfile(f) or not f.endswith((".json", ".md", ".py")): continue
        s = open(f, encoding="utf-8").read(); rel = os.path.relpath(f, ROOT)
        for bad in ("_workshop-", "html_to_json", "menu.json"):
            if bad in s: add("KIT-PATH", "error", rel, "-", f"names this repository: {bad} ({s.count(bad)} times)")
        if f.endswith(".json") and not f.endswith(".schema.json"): walk(json.loads(s), rel, os.path.relpath(f, KIT))
    for f, a, b, i in refs:
        if (a, b, i or None) not in have: add("KIT-PATH", "error", f, "-", f"points to a place that is not in the kit: {a}#{b} {i or ''}")

def check_folder_paths(pages, kind="fullstack"):
    """FOLDER-PATH: a checkpoint may name only folders that the strict folder lists of its workshop hold, at every depth."""
    sj = os.path.join(ROOT, "00_other-repo-tools", kind, "tools", "workshop-kit", "structure", "structure.json")
    if not os.path.exists(sj): return
    if not os.path.exists(sj) or not pages: return
    d = json.load(open(sj, encoding="utf-8"))
    E = [e for e in d["entries"] if e["kind"] == "folder"]; have = [(e["path"].rstrip("/").split("/"), e["closed"]) for e in E]
    have += [((m["path"] + e["path"][len(m["mirrors"]):]).rstrip("/").split("/"), e["closed"]) for m in E if "mirrors" in m for e in E if e["path"].startswith(m["mirrors"]) and e["path"] != m["mirrors"]]   # a test folder may hold the same subfolders as its source
    tops = sorted({h[0] for h, _ in have if not h[0].startswith("{")} | {"frontend", "backend", "shared"}, key=len, reverse=True)
    # frontend/, backend/ and shared/ at the root are named here on purpose: they are not in the lists, so they are refused (one monorepo structure)
    same = lambda a, b: re.fullmatch(re.sub(r"\\\{[a-z\\-]+\\\}", ".+", re.escape(a)), b) is not None
    RX = re.compile(r"(?<![\w/.\-\]@:*])((?:" + "|".join(map(re.escape, tops)) + r")/(?:[\w.\[\]*\-]+/)*)")
    exact = {e["path"] for e in E if "{" not in e["path"] and "[" not in e["path"]}
    RXB = re.compile(r"(?<![\w/.\-\]@:*])((?:" + "|".join(map(re.escape, tops)) + r")(?:/[\w\-]+)+)(?![\w/.\-])")
    homes = {re.sub(r"\{[^}]*\}|\[[^\]]*\]", "[]", e["path"].rstrip("/")) for e in E}
    RXR = re.compile(r"(?<![\w/.\-\]@:*])((?:docs|design|contracts|observability)(?:/[\w.\[\]*\-]+)+)(?![\w/\[\]\-])")
    for p in pages:
        s = page_text(p); rel = os.path.relpath(p, ROOT)
        for cid, body in re.findall(r'<strong>(\d+\.\d+) (?:&middot;|·) .*?<div class="sub">(.*?)</div></div></li>', s, re.S):
            t = html.unescape(re.sub(r"<[^>]+>", "", body)).replace("<", "[").replace(">", "]")
            for path in RX.findall(t):
                seg = path.rstrip("/").split("/")
                for n in range(1, len(seg) + 1):
                    hit = [c for h, c in have if len(h) == n and all(map(same, h, seg[:n])) and (h[0] == seg[0] or seg[0].startswith("["))]   # a root name must match word for word
                    if not hit: add("FOLDER-PATH", "error", rel, cid, f"folder not in the strict lists: {path}"); break
                    if not any(hit): break   # open folder: its inside is named by a tool
            for path in RXR.findall(t):
                path = path.rstrip(".-*"); like = re.sub(r"\[[^\]]*\]", "[]", path)
                if not re.search(r"\.[a-z]\w*$", path.split("/")[-1]) and like.rstrip("/") not in homes and path != "design/bug": add("RECORD-FORMAT", "error", rel, cid, f"record named without its file type: {path}")
            for path in RXB.findall(t):   # a listed folder named without its "/" reads as a file: the record has no home
                if path + "/" in exact: add("FOLDER-PATH", "error", rel, cid, f"folder named without its /: {path}")

GLANCE_RX = re.compile(r"(?<![\d.])(\d+) ([^()<>]*?) \((\d+\.\d+)(?:&ndash;|–|-)(\d+\.\d+)\)")
SPAN_RX = re.compile(r">(\d+)\.1 (?:&ndash;|–) \1\.(\d+)</span>")
def check_glance(pages):
    for path in pages:
        d = json.load(open(path, encoding="utf-8")); rel = os.path.relpath(path, ROOT)
        rng = {}
        cps = [c for lv in d.get("levels", []) for it in lv["items"] if it.get("group") for c in it["group"]["checkpoints"]]
        cps += [c for it in d.get("items", []) if it.get("checkpoints") for c in it["checkpoints"]]
        for c in cps: rng.setdefault(c["id"].split(".")[0], []).append(c["id"])
        for line in d.get("before", []) + [x for it in d.get("items", []) for x in ([it["html"]] if isinstance(it.get("html"), str) else it.get("html") or [])]:
            for m in SPAN_RX.finditer(line):
                g = m.group(1)
                if g in rng and (g + ".1", g + "." + m.group(2)) != (rng[g][0], rng[g][-1]):
                    add("GLANCE-RANGE", "error", rel, f"group {g}", f"range card shows {g}.1–{g}.{m.group(2)}, the group holds {rng[g][0]}–{rng[g][-1]}")
        on = False
        for line in d.get("before", []):
            if "At a glance" in line: on = True; continue
            if not on: continue
            if "Level" not in line and "&ndash;" not in line: on = False; continue
            for m in GLANCE_RX.finditer(line):
                g = m.group(1)
                if g in rng and (m.group(3), m.group(4)) != (rng[g][0], rng[g][-1]):
                    add("GLANCE-RANGE", "error", rel, f"group {g}", f"At a glance shows {m.group(3)}–{m.group(4)}, the group holds {rng[g][0]}–{rng[g][-1]}")

def check_flowcharts(pages, only):
    """FLOWCHART: every flowchart is its own file in 00_flowcharts/ and is shown once, right under the page lead."""
    used = collections.Counter()
    for p in pages:
        s = page_text(p); rel = os.path.relpath(p, ROOT)
        block = re.search(r"<!-- flowcharts:start -->(.*?)<!-- flowcharts:end -->", s, re.S)
        rest = s.replace(block.group(0), "") if block else s
        if any(len(x) > 900 for x in re.findall(r"<svg\b.*?</svg>", rest, re.S)) or re.search(r'<div class="pill[^"]*"[^>]*>Flow</div>', rest):
            add("FLOWCHART", "error", rel, "-", "flowchart drawn inside the page; move it to its own file in the 00_flowcharts/ folder of its workshop")
        if not block: continue
        before = re.sub(r"<style\b.*?</style>|<!--.*?-->", "", s[s.index("<section"):block.start()], flags=re.S)
        if re.search(r"<(?:div|table|ul|svg|iframe)\b", re.sub(r"<(h1|p)\b.*?</\1>", "", before, flags=re.S)):
            add("FLOWCHART", "error", rel, "-", "a flowchart is not the first thing under the page title and lead")
        for src in re.findall(r'<iframe class="flow-frame" src="([^"]+)"', block.group(1)):
            f = os.path.normpath(os.path.join(os.path.dirname(p), src)); used[f] += 1
            if not os.path.isfile(f): add("FLOWCHART", "error", rel, "-", f"flowchart file missing: {src}")
    if only: return
    for f in [x for w in WSS for x in glob.glob(os.path.join(w, "00_flowcharts", "**", "*.html"), recursive=True)]:
        for src, n in re.findall(r'data-count="([^"]+)"[^>]*>[^<]*?(\d+) checks', open(f, encoding="utf-8").read()):
            d = next((os.path.join(w, src) for w in WSS if os.path.exists(os.path.join(w, src)) or os.path.exists(os.path.join(w, src) + ".json")), os.path.join(WS, src)); pp = glob.glob(os.path.join(d, "*.json")) if os.path.isdir(d) else [d + ".json"]
            real = sum(len(re.findall(r"<strong>\d+\.\d+ (?:&middot;|·) ", page_text(x))) for x in pp)
            if real != int(n): add("FLOWCHART", "error", os.path.relpath(f, ROOT), "-", f"chart says {n} checks for {src}, the page has {real}")
        if used[f] != 1: add("FLOWCHART", "error", os.path.relpath(f, ROOT), "-", f"flowchart file shown on {used[f]} pages, expected 1")

def main():
    only = sys.argv[sys.argv.index("--phase") + 1] if "--phase" in sys.argv else None
    pages = sorted(p for w in WSS for p in glob.glob(os.path.join(w, "[0-9][0-9]_*", "**", "*.json"), recursive=True) if not os.path.relpath(p, w).startswith("00_") and (not only or os.path.relpath(p, w).startswith(only + "/")))
    counts = {}
    for p in pages: counts[os.path.relpath(p, ROOT)] = check_page(p)
    check_flowcharts(pages, only)
    check_glance(pages)
    if not only:
        check_kit()
        check_folder_paths([p for p in pages if "04_workshop-quant" not in p])
        check_folder_paths([p for p in pages if "04_workshop-quant" in p], "quant")
    listed = shell_pages(); files = set(counts)
    if not only:
        for f in sorted(files - listed): add("SHELL-MATCH", "error", f, "-", "page exists but is not in any workshop menu")
        for f in sorted(listed - files): add("SHELL-MATCH", "error", f, "-", "a workshop menu lists a page that does not exist")
    # HTML = JSON
    sj = os.path.join(WS, "..", "00_other-repo-tools", "fullstack", "tools", "workshop-kit", "structure", "structure.json")
    if os.path.exists(sj) and (not only or only == "02_folders"):
        d = json.load(open(sj)); jn = sum(len(G["checkpoints"]) for t in d["tabs"] for L in t["levels"] for G in L["groups"])
        hn = sum(v for k, v in counts.items() if k.startswith("02_workshop-fullstack/02_folders/"))
        if jn != hn: add("HTML-JSON", "error", "00_other-repo-tools/fullstack/tools/workshop-kit/structure/structure.json", "-", f"JSON {jn} checkpoints, HTML {hn}: run the converter")
    for jf in sorted(glob.glob(os.path.join(WS, "..", "00_other-repo-tools", "fullstack", "tools", "workshop-kit", "checklists", "*", "[0-9]*.json"))):
        d = json.load(open(jf))
        folder = kit_folder(jf)
        if only and folder.split("/")[1] != only: continue
        hn = sum(v for k, v in counts.items() if k.startswith(folder + "/"))
        if d["checkpointCount"] != hn: add("HTML-JSON", "error", os.path.relpath(jf, ROOT), "-", f"JSON {d['checkpointCount']} checkpoints, HTML {hn}: run the converter")
    # KIT-VERSION
    mv = re.search(r"WORKSHOP_VERSION = '([^']+)'", open(os.path.join(ROOT, "version.js"), encoding="utf-8").read()).group(1)
    KIT = os.path.join(WS, "..", "00_other-repo-tools", "fullstack", "tools", "workshop-kit")
    kit_files = [(sj, "manifestVersion")] + [(x, "checklistVersion") for x in sorted(glob.glob(os.path.join(KIT, "checklists", "*", "[0-9]*.json")))]
    kit_files += [(os.path.join(KIT, "drawdb", "engine-types.json"), "version")] + [(os.path.join(KIT, "drawdb", n + ".schema.json"), "x-version") for n in ("conceptual", "logical", "physical")]
    for kf, key in kit_files if not only and os.path.isdir(KIT) else []:
        kv = json.load(open(kf, encoding="utf-8")).get(key)
        if kv != mv: add("KIT-VERSION", "error", os.path.relpath(kf, ROOT), "-", f"{key} {kv}, version.js {mv}: run the converter")
    # WORK-ORDER
    MS = [menu(w["id"]) for w in workshops()]   # every ready workshop: its start pages and multi-page tabs carry cards
    primary = list(dict.fromkeys(p["path"] for M in MS for p in M["primary"]))
    tabs = list(dict.fromkeys((t["dir"], tuple(x for x, _ in tab_pages(t))) for M in MS for p in M["primary"] for t in M["tabs"][p["id"]]))
    lastid = lambda f: (re.findall(r'<strong>([0-9]+\.[0-9]+) (?:&middot;|·) ', page_text(f)) or [""])[-1]
    def passlock(f):  # pass 1 (outline) lock: the '… LOCKED' checkpoint in a 'Pass 1 lock' group is a valid work-order gate
        t = page_text(f)
        for m in re.finditer(r'<div class="pill"[^>]*>([^<]*Pass 1 lock[^<]*)</div>', t):
            for i, ti in re.findall(r'<strong>([0-9]+\.[0-9]+) (?:&middot;|·) ([^<]*)</strong>', t[m.end():t.find("</ul>", m.end())]):
                if ti.strip().endswith("LOCKED"): return i
        return None
    WO = re.compile(r'<div class="card card-accent-green work-order" data-work-order="([a-z]+)"[^>]*>(.*?)</tbody></table>', re.S)
    ROWS = re.compile(r'<tr data-step="([0-9]+)" data-ref="([^"]*)" data-gate="([^"]*)">(.*?)</tr>', re.S)
    def cards(f): return [(m.group(1), ROWS.findall(m.group(2)), m.group(2)) for m in WO.finditer(page_text(f))]
    expected = {}
    for f in primary: expected.setdefault(f, set()).add("phase" if "/01_overview/01_overall-flow/" not in f else "map")
    for d, pg in tabs:
        if len(pg) > 1: expected.setdefault(pg[0], set()).add("tab")
    for f, scopes in sorted(expected.items()):
        if only and f.split("/")[1] != only: continue
        cs = cards(f); got = {c[0] for c in cs}
        for sc in sorted(scopes - got): add("WORK-ORDER", "error", f, "-", f"no '{sc}' work-order card (where to start, steps in order)")
        for sc, rows, body in cs:
            if [int(r[0]) for r in rows] != list(range(1, len(rows) + 1)): add("WORK-ORDER", "error", f, sc, "steps are not numbered 1..n")
            for n, ref, gate, _ in rows:
                if not ref: continue
                if not os.path.exists(os.path.join(ROOT, ref)): add("WORK-ORDER", "error", f, f"step {n}", f"page {ref} does not exist"); continue
                if gate != lastid(ref) and gate != passlock(ref): add("WORK-ORDER", "error", f, f"step {n}", f"exit gate {gate} is not the last checkpoint {lastid(ref)} of {ref}: run 00_workshop-tools/work-order-cards/work_order_cards.py")
            vw = re.findall(r"\b(" + VAGUE + r")\b(?!-[A-Za-z])", txt(body), re.I)   # hyphenated compounds (high-risk) are defined terms
            if vw: add("WORK-ORDER", "error", f, sc, "vague word in work order: " + ", ".join(sorted(set(vw))))
            refs = {r[1] for r in rows}
            if sc == "tab":
                pg = next(p for d, p in tabs if p[0] == f)
                for x in pg:
                    if x not in refs: add("WORK-ORDER", "error", f, "tab", f"subtab {x} is not a step")
            if sc == "phase":
                ph = f.split("/")[1]
                for d, pg in tabs:
                    if d.split("/")[1] == ph and (d.split("/")[0] == f.split("/")[0] or d.startswith("01_workshop-shared/")) and not any(r.startswith(d + "/") for r in refs) and any(r for r in refs):
                        add("WORK-ORDER", "error", f, "phase", f"tab {d} is not a step")
    by_rule = collections.Counter((f["rule"], f["severity"]) for f in findings)
    by_phase = collections.defaultdict(collections.Counter)
    for f in findings: by_phase[f["page"].split("/")[1]][f["rule"]] += 1
    report = {"checkedOn": datetime.date.today().isoformat(), "tool": "00_workshop-tools/html-checkpoint-checker/check_html.py",
              "pages": len(pages), "checkpoints": sum(counts.values()),
              "errors": sum(1 for f in findings if f["severity"] == "error"), "warnings": sum(1 for f in findings if f["severity"] == "warning"),
              "byRule": {f"{r} ({s})": n for (r, s), n in sorted(by_rule.items())},
              "byPhase": {k: dict(v) for k, v in sorted(by_phase.items())}, "findings": findings}
    out_dir = os.path.join(ROOT, ".IDE_Plans", "workshop-check"); os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{report['checkedOn']}-report.json")
    json.dump(report, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"pages {report['pages']} · checkpoints {report['checkpoints']} · errors {report['errors']} · warnings {report['warnings']}")
    for k, v in report["byRule"].items(): print(f"  {k:28} {v}")
    print("report:", os.path.relpath(out, ROOT))
    sys.exit(1 if report["errors"] else 0)
main()
