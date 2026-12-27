"""HTML to JSON converter: builds 00_other-repo-tools/fullstack/tools/workshop-kit/structure/structure.json from the 11 Folders-tab pages.
The "Strict folder list" table on each Folders page is the source of the entries.
Run:  python3 00_workshop-tools/html-to-json-converter/html_to_json.py folders
"""
import json, re, sys, os
import html as _h, glob as _g
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pages"))
from pages import html_of
KIND = globals().get("KIND", "fullstack")   # fullstack or quant: the workshop whose Folders pages are read
WSDIR = {"fullstack": "02_workshop-fullstack", "quant": "04_workshop-quant"}[KIND]
FOLDERS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", WSDIR, "02_folders"))
OUT = os.path.join(os.path.dirname(FOLDERS), "..", "00_other-repo-tools", KIND, "tools", "workshop-kit", "structure", "structure.json")  # copy-ready project kit

# The "Strict folder list" table on each Folders page is the one source of the entries.
def _cell(x): return _h.unescape(re.sub(r"<[^>]+>", "", x)).strip()
def read_entries():
    out = []
    for page in sorted(_g.glob(os.path.join(FOLDERS, "[0-9][0-9]_*", "01_*.json"))):
        t = html_of(page); stage = os.path.basename(os.path.dirname(page))[3:]
        table = re.search(r'<table class="layer-table" data-folders>(.*?)</table>', t, re.S); assert table, f"no folder list: {page}"
        found = re.findall(r'<tr data-entry="([^"]*)"><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>', table.group(1))
        assert len(found) == table.group(1).count("<tr") - 1, f"unreadable row: {page}"
        for flags, path, when, inside, purpose in found:
            path, when, inside = _cell(path).replace("[", "{").replace("]", "}"), _cell(when), _cell(inside)
            e = {"path": path, "kind": "folder" if path.endswith("/") else "file", "stage": stage}
            if when == "From the start": e["presence"] = "required"
            elif when == "Optional": e["presence"] = "optional"
            else:
                assert when.startswith("When "), (path, when)
                e["presence"] = "conditional"; e["condition"] = when[5:].replace("[", "{").replace("]", "}")
            e["purpose"] = _cell(purpose)
            if e["kind"] == "folder":
                e["closed"] = not inside.startswith("Open: ")
                if inside.startswith("Open: "): e["openReason"] = inside[6:]
                elif inside.startswith("Same subfolders as "): e["mirrors"] = inside[19:].replace("[", "{").replace("]", "}")
                else: assert inside == "Only the subfolders listed here", (path, inside)
            else: assert inside == "—", (path, inside)
            for x in flags.split():
                k, v = x.split("=", 1); e[k] = (v == "true") if v in ("true", "false") else v
            out.append(e)
    return out

PLACEHOLDERS = {
  "variables": {
    "feature-name": {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "user-login"},
    "feature-id":   {"pattern": "^FEAT-[0-9]{3,}$", "example": "FEAT-001"},
    "feature-flow": {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "sign-up-to-first-order"},
    "page-id":      {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "home"},
    "provider":     {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "payment-provider"},
    "service":      {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "api"},
    "alert-name":   {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "api-error-rate-high"},
    "alert-file":   {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "api"},
    "dashboard":    {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "api-overview"},
    "topic":        {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "database-engine"},
    "name":         {"pattern": "^[a-z0-9]+([._-][a-z0-9]+)*$", "example": "libfoo"},
    "system":       {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "old-billing"},
    "slice-id":     {"pattern": "^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$", "example": "FEAT-001-S1"},
    "gate":         {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "design-gate"},
    "description":  {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "add-email-index"},
    "verification-doc": {"pattern": "^(plan|elements|report|go-no-go)$", "example": "plan"},
    "adr-number":   {"pattern": "^[0-9]{4}$", "example": "0001"},
    "release":      {"pattern": "^v?[0-9]+\\.[0-9]+\\.[0-9]+$", "example": "1.2.0"},
    "version":      {"pattern": "^v?[0-9]+\\.[0-9]+\\.[0-9]+$", "example": "1.2.0"},
    "locale":       {"pattern": "^[a-z]{2,3}(_[A-Z]{2})?$", "example": "en"},
    "date":         {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$", "example": "2026-12-08"},
    "month":        {"pattern": "^[0-9]{4}-[0-9]{2}$", "example": "2026-12"},
    "year":         {"pattern": "^[0-9]{4}$", "example": "2026"},
    "seq":          {"pattern": "^[0-9]{4}$", "example": "0001"},
    "timestamp":    {"pattern": "^[0-9]{14}$", "example": "20261208093000"},
    "defect-id":    {"pattern": "^DEF-[0-9]{4}$", "example": "DEF-0001"},
    "ext":          {"pattern": "^[a-z0-9]+$", "example": "yaml"},
    "version-code": {"pattern": "^[0-9]+$", "example": "42"},
    "app": {"pattern": "^(?!(frontend|backend)$)[a-z0-9]+([_-][a-z0-9]+)*$", "example": "admin-site"},
    "phase": {"pattern": "^[a-z]+$", "example": "design"},
    "phase-folder": {"pattern": "^(0[1-9]|1[0-2])_[a-z-]+$", "example": "05_design"},
    "tool": {"pattern": "^(?!(structure|checklists|drawdb|master-files|templates|sequence)$)[a-z0-9]+([_-][a-z0-9]+)*$", "example": "report-builder"},
    "package": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "date-utils"},
    "engine": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "pricing"},
    "module": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "tax-rules"},
    "external-system": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "payment-provider"},
    "run-mode": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "batch"},
    "schema-version": {"pattern": "^v[0-9]{3}$", "example": "v002"},
    "area": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "imports"},
    "study": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "search-ranking"},
    "dataset": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "postal-codes"},
    "model": {"pattern": "^[a-z0-9]+([_-][a-z0-9]+)*$", "example": "demand-forecast"},
    "test-ext":     {"pattern": "^[a-z0-9]+(\\.[a-z0-9]+)*$", "example": "test.ts"}
  },
  "tailoring": {
    "platform-folder":        {"example": ".github", "description": "Source-platform folder"},
    "toolchain-version-file": {"example": ".fvmrc", "description": "SDK / runtime version pin file"},
    "workspace-file":         {"example": "package.json", "description": "Root file that lists the apps and packages"},
    "hooks-config":           {"example": ".pre-commit-config.yaml", "description": "Pre-commit hooks file"},
    "editor-folder":          {"example": ".vscode", "description": "Editor settings folder"},
    "agent-tool-folder":      {"example": ".claude", "description": "AI agent tool folder (settings, hooks)"},
    "tool-pointer-file":      {"example": "CLAUDE.md", "description": "Tool rule-file pointer to AGENTS.md"},
    "dependency-bot-config":  {"example": ".github/dependabot.yml", "description": "Dependency update bot file"},
    "generated":              {"example": "generated", "description": "Folder for generated clients and stubs"},
    "dependency-file":        {"example": "package.json", "description": "Back-end dependency manifest"},
    "lock-file":              {"example": "package-lock.json", "description": "Back-end lock file"},
    "app-entry-point":        {"example": "main.ts", "description": "Back-end entry point file"},
    "container-file":         {"example": "Containerfile", "description": "Container build file"},
    "test-config":            {"example": "playwright.config.ts", "description": "Test runner configuration file"},
    "checker":                {"example": "check_structure.py", "description": "Structure checker script"}
  }
}

if KIND == "quant":   # placeholders used only by the quant folder lists
    PLACEHOLDERS["variables"].update({
        "strategy-id": {"pattern": "^STRAT-[0-9]{3,}$", "example": "STRAT-001"},
        "venue":       {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "venue-a"},
        "environment": {"pattern": "^(research|paper|staging|production)$", "example": "paper"}})
entries = read_entries()

# integrity checks before writing
paths = [e["path"] for e in entries]
dups = {p for p in paths if paths.count(p) > 1}
assert not dups, dups
known = set(PLACEHOLDERS["variables"]) | set(PLACEHOLDERS["tailoring"])
used = set(re.findall(r"\{([a-z-]+)\}", " ".join(paths)))
assert used <= known, used - known
folders = {p for p in paths if p.endswith("/")}
for p in paths:  # strict at every depth: the direct parent folder of every path is listed, unless an open folder stands above it
    parts = p.rstrip("/").split("/")[:-1]; ups = ["/".join(parts[:n]) + "/" for n in range(1, len(parts) + 1)]
    opened = any(e["path"] in ups and not e["closed"] for e in entries if e["kind"] == "folder")
    assert opened or all(u in folders for u in ups), f"parent folder missing: {p}"
for e in entries: assert "mirrors" not in e or e["mirrors"] in folders, e
PAGES = FOLDERS
def _txt(x): return _h.unescape(re.sub(r"<[^>]+>", "", x)).strip()
def _split(sub):
    """'condition (citation).' -> (condition, citation); citation = last balanced (...) group."""
    t = sub.rstrip()
    if t.endswith("."): t = t[:-1]
    if not t.endswith(")"): return sub.strip(), ""
    depth = 0
    for i in range(len(t) - 1, -1, -1):
        if t[i] == ")": depth += 1
        elif t[i] == "(":
            depth -= 1
            if depth == 0: return t[:i].rstrip(), t[i+1:-1]
    return sub.strip(), ""
def read_tab(path):
    t = html_of(path)
    slug = os.path.basename(os.path.dirname(path))
    tab = {"order": int(slug[:2]), "stage": slug[3:], "page": WSDIR + "/02_folders/" + slug + "/" + os.path.basename(path),
           "title": _txt(re.search(r"<h1>(.*?)</h1>", t).group(1)), "lead": _txt(re.search(r'<p class="lead">(.*?)</p>', t, re.S).group(1)),
           "syntax": _h.unescape(re.sub(r"<[^>]+>", "", re.search(r"<pre[^>]*>(.*?)</pre>", t, re.S).group(1))).split("\n"),
           "levels": []}
    for lv in re.split(r'<div class="level-box"', t)[1:]:
        m = re.search(r'<span[^>]*>Level ([0-9]+) — (.*?)</span>', lv)
        note = re.search(r'<p class="muted"[^>]*>(.*?)</p>', lv)
        L = {"level": int(m.group(1)), "title": _txt(m.group(2)), "confirm": _txt(note.group(1)) if note else "", "groups": []}
        for gp in re.split(r'<div class="pill"', lv)[1:]:
            gm = re.search(r'>([0-9]+) (?:&middot;|·) (.*?)</div>', gp)
            G = {"group": int(gm.group(1)), "title": _txt(gm.group(2)), "checkpoints": []}
            for cid, ctitle, csub in re.findall(r'<strong>([0-9]+\.[0-9]+) &middot; (.*?)</strong><div class="sub">(.*?)</div></div></li>', gp, re.S):
                cond, cite = _split(_txt(csub))
                G["checkpoints"].append({"id": cid, "title": _txt(ctitle), "condition": cond, "citation": cite})
            L["groups"].append(G)
        tab["levels"].append(L)
    tab["references"] = [dict(zip(("source", "whatItDoes", "point"), map(_txt, r)))
                         for r in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>", t)]
    sb = re.search(r"Standards basis: (.*?)</p>", t)
    tab["standardsBasis"] = [x.strip() for x in _txt(sb.group(1)).split(" · ")] if sb else []
    import sys as _sys; _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from work_order import parse as _wo
    wo = _wo(t, tab["page"])
    if wo: tab["workOrder"] = wo
    return tab
tabs = [read_tab(p) for p in sorted(_g.glob(os.path.join(PAGES, "[0-9][0-9]_*", "01_*.json")))]
cps = [c for tb in tabs for L in tb["levels"] for G in L["groups"] for c in G["checkpoints"]]
nocite = [(tb["stage"], c["id"]) for tb in tabs for L in tb["levels"] for G in L["groups"] for c in G["checkpoints"] if not c["citation"]]
for tb in tabs:  # IDs strictly ascending in page order, gate last
    ids = [tuple(map(int, c["id"].split("."))) for L in tb["levels"] for G in L["groups"] for c in G["checkpoints"]]
    assert ids == sorted(ids) and len(ids) == len(set(ids)), tb["stage"]
stages = [tb["stage"] for tb in tabs]
assert {e["stage"] for e in entries} <= set(stages), {e["stage"] for e in entries} - set(stages)

# Drift check: every file or folder name in the HTML trees has a JSON entry.
# Covered elsewhere: neverCommitted patterns and naming examples matched by placeholder entries.
COVERED = {"FEAT-001.md", "[release]/YYYYMMDDHHMMSS-FEAT-NNN-[feature-name]-[description].sql",
           "verification/[feature]-plan.md", "-elements.md", "-report.md", "-go-no-go.md", "DEF-NNNN.md"}
def _norm(x):
    x = re.sub(r"\[([a-zA-Z-]+)\]", r"{\1}", x)
    for a in ("YYYY-MM-DD", "YYYY-MM", "YYYY", "FEAT-NNN", "NNNN"): x = x.replace(a, "{x}")
    return re.sub(r"\{[a-zA-Z-]+\}", "*", x).strip("/").split("/")[-1]
_have = {_norm(e["path"]) for e in entries}
_never = {_norm(x) for x in ["build/", ".dart_tool/", "coverage/", "tmp/", "*.log", "*.bak", "*.orig", "*.swp", ".DS_Store", "Thumbs.db", ".env", "key.properties", "*.jks", "*.keystore", ".IDE_Plans/"]}
drift = []
for tb in tabs:
    for line in tb["syntax"]:
        code = re.sub(r"^[│├└─\s]+", "", line.split("#")[0])
        for tok in re.split(r"\s+·\s+|\s+", code):
            tok = tok.strip(" ·,()")
            if not re.search(r"[./]", tok) or tok in COVERED or tok in ("(ignore", "file):", "(generated)"): continue
            n = _norm(tok)
            if n and n not in _have and n not in _never: drift.append((tb["stage"], tok))
assert not drift, drift

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
from map_version import map_version
from kit_ref import to_kit
from output_rule import OUTPUT_RULE, RULE_SCHEMA
manifest = {
  "$schema": "./structure.schema.json",
  "manifestVersion": map_version(),
  "outputRule": OUTPUT_RULE,
  "title": {"fullstack": "Repository folder structure — web + Android full-stack application", "quant": "Repository folder structure — quantitative research and trading platform"}[KIND],
  "source": "Architecture Map · Folders",
  "rules": {
    "unlistedTopLevel": "error",
    "unlistedFolderInClosedFolder": "error",
    "missingRequired": "error",
    "neverCommittedPresent": "error",
    "duplicateContent": "error",
    "folderNameCase": "kebab-case",
    "duplicateHash": "SHA-256",
    "duplicateAllowed": ["**/LICENSE", "**/.gitkeep", "**/README.md"],
    "documentsListed": False
  },
  "neverCommitted": {"fullstack": ["build/", ".dart_tool/", "coverage/", "tmp/", "*.log", "*.bak", "*.orig", "*.swp",
                     ".DS_Store", "Thumbs.db", ".env", "key.properties", "*.jks", "*.keystore", ".IDE_Plans/"],
                     "quant": ["build/", "coverage/", "tmp/", "*.log", "*.bak", "*.orig", "*.swp", ".DS_Store", "Thumbs.db",
                     ".env", "*.pem", "*.key", ".ipynb_checkpoints/", "__pycache__/", ".venv/", ".IDE_Plans/"]}[KIND],
  "placeholders": PLACEHOLDERS,
  "entries": entries,
  "tabs": tabs
}
with open(OUT, "w") as f:
    json.dump(to_kit(manifest), f, indent=2, ensure_ascii=False); f.write("\n")
SCHEMA = os.path.join(os.path.dirname(OUT), "structure.schema.json")  # the rule text in the schema follows output_rule.py
with open(SCHEMA, encoding="utf-8") as f: sch = json.load(f)
sch["properties"]["outputRule"] = RULE_SCHEMA
with open(SCHEMA, "w", encoding="utf-8") as f: json.dump(sch, f, indent=2, ensure_ascii=False); f.write("\n")
from collections import Counter
print(len(entries), "entries ·", len(tabs), "tabs ·", len(cps), "checkpoints · without citation:", nocite)
print(len(entries), "entries"); print(Counter(e["stage"] for e in entries)); print(Counter(e["presence"] for e in entries))
