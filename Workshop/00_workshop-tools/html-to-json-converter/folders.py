"""HTML to JSON converter: builds Workshop/00_other-repo-tools/tools/structure/structure.json from the 11 Folders-tab pages.
The SRC block below is a line-for-line copy of the folder syntax cards in
Workshop/02_folders/NN_<stage>/01_<stage>.html. Change the tab and this block together.
Run:  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py folders
"""
import json, re, sys, os
FOLDERS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "02_folders"))
OUT = os.path.join(os.path.dirname(FOLDERS), "00_other-repo-tools", "tools", "structure", "structure.json")  # copy-ready project kit

# line: path ; presence ; purpose [; key=value ...]
# presence: R required · O optional · C:<condition> conditional
SRC = r"""
@overview
README.md ; R ; What the project is, how to run it, link to docs/README.md
LICENSE ; R ; Licence in every repository (cannot be inherited)
NOTICE ; R ; Third-party licence notices generated from the SBOM ; generated=true
CONTRIBUTING.md ; R ; How to propose a change
CODE_OF_CONDUCT.md ; R ; Community conduct rules
SECURITY.md ; R ; How to report a vulnerability and which versions are supported
SUPPORT.md ; R ; Where users get help
GOVERNANCE.md ; R ; Who decides
MAINTAINERS.md ; R ; Who maintains
CHANGELOG.md ; R ; One section per release (Keep a Changelog)
CODEOWNERS ; R ; Owner per top-level folder (root or inside the platform folder)
AGENTS.md ; R ; Rules for coding agents; tool-specific files point here
.editorconfig ; R ; Editor formatting baseline
.gitattributes ; R ; Line endings and diff rules
.gitignore ; R ; Ignore file; holds every pattern in neverCommitted
.env.example ; R ; Every environment variable with placeholder values only
{toolchain-version-file} ; R ; Pins the SDK and runtime versions
{hooks-config} ; R ; Pre-commit hooks: format, lint, secret scan, structure check
.devcontainer/ ; R ; Reproducible development environment
.devcontainer/devcontainer.json ; R ; Dev container definition
{editor-folder}/ ; O ; Recommended editor extensions only
{platform-folder}/ ; R ; Source-platform configuration
{platform-folder}/workflows/ ; R ; Pipelines: ci, deploy-staging, deploy-production, structure-check
{platform-folder}/pull_request_template.md ; R ; Pull request template
{platform-folder}/ISSUE_TEMPLATE/ ; R ; Issue templates
{dependency-bot-config} ; R ; Dependency update bot configuration
docs/ ; R ; People-read records: requirements, implementation, testing, review, release, maintenance
design/ ; R ; Design baseline, one folder per design area ; readOnlyAfter=design-gate
contracts/ ; R ; API, event and layer contracts (machine-read source of truth) ; readOnlyAfter=contract-lock
observability/ ; R ; Telemetry plan, SLOs, alerts, dashboards, runbooks, collector config ; readOnlyAfter=observability-lock
frontend/ ; R ; Flutter app (Android + web)
backend/ ; R ; Server code
db/ ; R ; Liquibase changelogs, seeds, schema snapshot
tests/ ; R ; Integration, end-to-end, contract, performance, security tests
config/ ; R ; Environment examples and scripts
deploy/ ; C:deployment manifests are not kept in a separate configuration repository ; Container files and manifests
shared/ ; C:code is used by 2 or more deployable parts ; Shared code
third_party/ ; C:no package manager can supply the code ; Vendored code, one folder per upstream project
third_party/{name}/ ; C:no package manager can supply the code ; Vendored code
third_party/{name}/README.md ; C:the vendored folder exists ; Upstream URL, version or commit, licence, local patches, owner
third_party/{name}/LICENSE ; C:the vendored folder exists ; Upstream licence
third_party/{name}/src/ ; C:the vendored folder exists ; Upstream code, unchanged except listed patches
legacy/ ; C:a strangler migration is replacing an imported system ; Imported legacy systems, one folder each
legacy/{system}/ ; C:a strangler migration is replacing an imported system ; Imported legacy code, deleted at decommission
tools/ ; R ; Project developer tools; tools/structure/ holds the structure standard and checker
tmp/ ; O ; Local scratch only, never committed ; committed=false
.IDE_Plans/ ; O ; Temporary plans, drafts, reports and work artifacts; ignored, never committed ; committed=false

@agents
.agents/ ; C:AI coding agents are used ; AI agent files, tool-neutral, kept apart from product code and tests/
.agents/guards/ ; C:AI coding agents are used ; One script per guard plus one runner; git hooks, the pipeline and tool adapters call the runner
.agents/guard-tests/ ; C:AI coding agents are used ; Per mistake ID one failing and one passing case, pinned by hash
.agents/settings/ ; C:AI coding agents are used ; Tool-neutral permission source: allow list, deny list, write scope
.agents/skills/ ; O ; Agent skills, a path read by some agent tools
{agent-tool-folder}/ ; C:AI coding agents are used ; Adapter hooks and generated settings for one approved tool
{tool-pointer-file} ; C:an approved tool does not read AGENTS.md ; Pointer file of 5 lines or fewer that loads AGENTS.md
@requirements
docs/README.md ; R ; Folder map: every folder in the repository, purpose, owner
docs/planning/ ; R ; Living requirement documents, one file each, updated in place ; closed=true
docs/planning/locks/ ; R ; Pass 1 (outline) lock records, one per two-pass Requirements tab ; closed=true
docs/specs/ ; R ; Feature specs ; closed=true
docs/user/ ; R ; User documentation, one article type per folder ; closed=true
docs/user/tutorials/ ; R ; Tutorials
docs/user/how-to/ ; R ; How-to guides
docs/user/reference/ ; R ; Reference
docs/user/explanation/ ; R ; Explanation
docs/user/admin/ ; C:the app has admin roles ; Admin documentation
docs/onboarding/ ; R ; Onboarding
docs/archive/{year}/ ; O ; Retired documents without a status field; each links to its replacement ; repeat=true

@design
design/architecture/ ; R ; System Architecture ; closed=true
design/architecture/adr/ ; R ; Architecture decisions (MADR) ; closed=true
design/architecture/locks/ ; R ; Pass 1 (outline) lock records, one per two-pass System Architecture subtab ; closed=true
design/frontend/ ; R ; Front End design ; closed=true
design/frontend/pages/ ; R ; Page specs ; closed=true
design/frontend/stitch/ ; R ; Stitch exports and screen links
design/frontend/CHANGELOG.md ; R ; Front-end design changes
design/db/ ; R ; Database design ; closed=true
design/db/erd/ ; R ; One DrawDB file per model level, built 1 to 3 ; closed=true
design/db/erd/README.md ; R ; Level map: entity to logical table to physical table
design/db/coverage/ ; R ; Requirements Coverage ; closed=true
design/db/locks/ ; R ; Pass 1 (outline) lock records, one per Database subtab ; closed=true
design/db/governance/ ; R ; Data governance and security ; closed=true
design/db/operations/ ; R ; Operations and resilience ; closed=true
design/db/verification/ ; R ; Verification evidence ; closed=true
design/db/adr/ ; R ; Database decisions ; closed=true
design/backend/ ; R ; Back End design ; closed=true
design/backend/locks/ ; R ; Pass 1 (outline) lock records, one per two-pass Back End subtab ; closed=true
design/security/ ; R ; Security design ; closed=true
design/integration/ ; R ; Integration design ; closed=true
design/integration/fixtures/{provider}/ ; C:the project has third-party integrations ; Recorded provider fixtures ; repeat=true
design/deployment/ ; R ; Deployment design ; closed=true
design/deployment/adr/ ; R ; Deployment decisions
design/nfr/ ; R ; Non-functional design ; closed=true
contracts/openapi.yaml ; R ; Root OpenAPI 3.1 / 3.2 document; $ref to paths/, bundled to one file
contracts/paths/ ; R ; Level 1 fragments ; closed=true
contracts/asyncapi.yaml ; C:the system has asynchronous events ; Events (AsyncAPI 3.0)
contracts/shared/ ; O ; Common types reused by 2 or more contracts
contracts/.spectral.yaml ; R ; Style ruleset
contracts/execution/ ; R ; Contract Build records ; closed=true
contracts/locks/ ; R ; Pass 1 (outline) lock records, one per contract stage ; closed=true
contracts/adr/ ; R ; Contract decisions
contracts/CHANGELOG.md ; R ; Contract changes
observability/slo/ ; R ; OpenSLO documents ; closed=true
observability/alerts/ ; R ; Alert rules
observability/dashboards/ ; R ; Dashboards
observability/runbooks/ ; R ; Runbooks, one home ; closed=true
observability/collector.yaml ; R ; Collector configuration
observability/adr/ ; R ; Observability decisions

@implementation
frontend/lib/ ; R ; Flutter source
frontend/lib/main.dart ; R ; App entry point
frontend/lib/core/ ; R ; Shared code; imports nothing from features/
frontend/lib/core/theme/app_theme.dart ; R ; Generated from design/frontend/tokens.json ; generated=true
frontend/lib/core/theme/ ; R ; Theme generated from the design tokens
frontend/lib/core/router/ ; R ; Routing
frontend/lib/core/widgets/ ; R ; Shared widgets
frontend/lib/core/network/ ; R ; Network client
frontend/lib/core/storage/ ; R ; Local storage
frontend/lib/core/constants/ ; R ; Constants
frontend/lib/core/utils/ ; R ; Utilities
frontend/lib/l10n/ ; R ; Translations ; closed=true
frontend/lib/l10n/app_{locale}.arb ; R ; One per locale, read by gen-l10n ; repeat=true
frontend/lib/features/ ; R ; One folder per feature ; closed=true
frontend/lib/features/{feature-name}/ ; R ; One per feature ID ; repeat=true
frontend/lib/features/{feature-name}/data/ ; R ; Repositories, API calls, models ; repeat=true
frontend/lib/features/{feature-name}/domain/ ; R ; Use cases, entities (no Flutter imports) ; repeat=true
frontend/lib/features/{feature-name}/presentation/ ; R ; Pages, widgets, state ; repeat=true
frontend/test/ ; R ; Unit and widget tests, mirrors lib/; goldens/ for screenshot tests
frontend/integration_test/ ; R ; Flutter integration tests
frontend/assets/ ; R ; Assets
frontend/assets/images/ ; O ; Images
frontend/assets/fonts/ ; O ; Fonts
frontend/android/ ; R ; Framework-owned Android project
frontend/android/gradle/verification-metadata.xml ; R ; Gradle dependency verification
frontend/android/app/src/main/res/values/strings.xml ; R ; App name only; all other text in ARB files
frontend/web/ ; R ; Web host files
frontend/web/index.html ; R ; Web entry page
frontend/web/manifest.json ; R ; Web app manifest
frontend/web/robots.txt ; R ; Crawler rules
frontend/web/sitemap.xml ; R ; Sitemap
frontend/web/.well-known/assetlinks.json ; C:Android App Links are not served by the web host ; Android App Links
frontend/store/ ; R ; Store listing text per locale ; closed=true
frontend/pubspec.yaml ; R ; Dependencies
frontend/pubspec.lock ; R ; Lock file
frontend/analysis_options.yaml ; R ; Lint rules
frontend/l10n.yaml ; R ; Localisation generator config
backend/src/ ; R ; Server source
backend/src/features/ ; R ; One folder per feature ; closed=true
backend/src/features/{feature-name}/ ; R ; Controller, service, repository per feature ; repeat=true
backend/src/shared/ ; R ; Middleware, error handlers, config, logging, health, metrics
backend/src/shared/config/ ; R ; Configuration loading
backend/src/shared/logging/ ; R ; Logging setup
backend/src/shared/health/ ; R ; Health endpoints
backend/src/shared/metrics/ ; R ; Metrics setup
backend/src/{app-entry-point} ; R ; Server entry point
backend/tests/ ; R ; Back-end tests, mirrors src/features/
backend/{dependency-file} ; R ; Dependency manifest
backend/{lock-file} ; R ; Lock file
db/changelog/ ; R ; Liquibase changelogs ; closed=true
db/changelog/db.changelog-master.yaml ; R ; Includes only, no changesets
db/changelog/{release}/ ; R ; One folder per release ; repeat=true
db/seeds/ ; R ; Seed data
db/seeds/reference/ ; R ; Reference data
db/seeds/test/ ; R ; Test data
db/schema/ ; R ; Generated schema snapshot ; generated=true
db/liquibase.properties ; R ; No credentials; they come from the environment
{generated}/ ; R ; Clients and server stubs generated from contracts/; never hand-edited ; generated=true
config/env/ ; R ; Environment examples ; closed=true
config/scripts/ ; R ; setup-local, run-local, backup, restore, release, rollback, smoke-test
docs/stack/ ; R ; Stack records ; closed=true
docs/ai/ ; R ; AI-assisted build records ; closed=true
docs/build/ ; R ; Build order records
docs/verification/ ; R ; Contract verification records ; closed=true
docs/evidence/ ; R ; Evidence store
docs/evidence/README.md ; R ; Evidence index
docs/evidence/{feature-name}/ ; R ; Evidence per feature ; repeat=true
docs/evidence/release-{version}/ ; R ; Evidence per release: SBOM, provenance, test and scan results, checksums ; repeat=true
docs/implementation/ ; R ; Implementation exit ; closed=true

@testing
tests/integration/ ; R ; Integration tests
tests/e2e/ ; R ; End-to-end tests
tests/contract/ ; R ; Provider and consumer contract tests
tests/performance/ ; R ; Load scripts and thresholds
tests/accessibility/ ; R ; Automated accessibility checks per page
tests/security/ ; R ; DAST config, abuse cases
tests/characterization/{system}/ ; C:a legacy system is being replaced ; Pins legacy behaviour before replacement ; repeat=true
tests/fixtures/ ; R ; Synthetic test data, factories
tests/helpers/ ; R ; Test helpers
tests/{test-config} ; R ; Test runner configuration
docs/testing/ ; R ; Testing records ; closed=true
docs/testing/plan/ ; R ; Test plans
docs/testing/cases/ ; R ; Test cases
docs/testing/reports/{release}/ ; R ; Completion report, defect summary, coverage ; repeat=true
docs/testing/defects/ ; R ; Defect records or tracker export

@review
docs/reviews/ ; R ; Review records ; closed=true
docs/reviews/README.md ; R ; Index: review, date, decision, record link
docs/reviews/{gate}/ ; R ; One folder per gate ; repeat=true
docs/reviews/audits/ ; R ; Configuration audits

@release
docs/release/ ; R ; Release records ; closed=true
docs/release/compliance/ ; R ; Published compliance texts ; closed=true
docs/release/{version}/ ; R ; One folder per release ; repeat=true
frontend/store/{locale}/ ; R ; Title, descriptions, changelogs, images per locale ; repeat=true
frontend/store/{locale}/changelogs/ ; R ; Store release notes per version code ; repeat=true
frontend/store/{locale}/images/ ; R ; Store listing images ; repeat=true
deploy/base/ ; C:deployment manifests are not kept in a separate configuration repository ; Shared manifests
deploy/overlays/ ; C:deployment manifests are not kept in a separate configuration repository ; One overlay per environment
deploy/overlays/staging/ ; C:deployment manifests are not kept in a separate configuration repository ; Staging overlay
deploy/overlays/production/ ; C:deployment manifests are not kept in a separate configuration repository ; Production overlay
deploy/compose.{ext} ; C:deployment manifests are not kept in a separate configuration repository ; Local and staging stack
deploy/README.md ; C:deployment manifests are not kept in a separate configuration repository ; How to release and how to roll back
deploy/{container-file} ; C:deployment manifests are not kept in a separate configuration repository ; Pinned base image, non-root

@maintenance
docs/operations/ ; R ; Operations records ; closed=true
docs/operations/incidents/ ; R ; Incident records
docs/operations/postmortems/ ; R ; Blameless postmortems
docs/operations/problems/ ; R ; Problem records
docs/operations/changes/ ; R ; Change records
docs/operations/vulnerabilities/ ; R ; Vulnerability records
docs/operations/contract-monitoring/ ; R ; Contract monitoring per period
docs/operations/slo-reports/ ; R ; SLO reports per period
docs/migration/{system}/ ; C:a legacy system is being replaced ; Migration records ; repeat=true

@restructure
docs/restructure/ ; C:an existing repository is restructured ; Restructure records, one folder per run ; closed=true
docs/restructure/{date}/ ; C:an existing repository is restructured ; One restructure run ; repeat=true
.git-blame-ignore-revs ; C:an existing repository is restructured ; Move-only commits, 1 SHA per line with a comment

@folder-lock
tools/structure/ ; R ; The standard, copied from the Folders tab ; closed=true
tools/structure/structure.json ; R ; Tailored manifest; tailoredFrom = master version
tools/structure/structure.schema.json ; R ; Validates structure.json
tools/structure/{checker} ; R ; Compares the repository with structure.json, JSON output
docs/adr/ ; R ; Project-level decisions
docs/reviews/folder-lock/ ; R ; Folder Lock reviews
{platform-folder}/workflows/structure-check ; R ; Pipeline job: fails on any structure error ; pathIsPrefix=true
"""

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
    "test-ext":     {"pattern": "^[a-z0-9]+(\\.[a-z0-9]+)*$", "example": "test.ts"}
  },
  "tailoring": {
    "platform-folder":        {"example": ".github", "description": "Source-platform folder"},
    "toolchain-version-file": {"example": ".fvmrc", "description": "SDK / runtime version pin file"},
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

entries, stage = [], None
for raw in SRC.strip().splitlines():
    line = raw.strip()
    if not line: continue
    if line.startswith("@"): stage = line[1:]; continue
    parts = [p.strip() for p in line.split(" ; ")]
    path, pres, purpose, extras = parts[0], parts[1], parts[2], parts[3:]
    e = {"path": path, "kind": "folder" if path.endswith("/") else "file", "stage": stage}
    if pres == "R": e["presence"] = "required"
    elif pres == "O": e["presence"] = "optional"
    else:
        assert pres.startswith("C:"), line
        e["presence"] = "conditional"; e["condition"] = pres[2:]
    e["purpose"] = purpose
    for x in extras:
        k, v = x.split("=", 1)
        e[k] = (v == "true") if v in ("true", "false") else v
    entries.append(e)

# integrity checks before writing
paths = [e["path"] for e in entries]
dups = {p for p in paths if paths.count(p) > 1}
assert not dups, dups
known = set(PLACEHOLDERS["variables"]) | set(PLACEHOLDERS["tailoring"])
used = set(re.findall(r"\{([a-z-]+)\}", " ".join(paths)))
assert used <= known, used - known
folders = {p for p in paths if p.endswith("/")}
for p in paths:  # every parent folder listed (except the root)
    parent = p.rstrip("/").rsplit("/", 1)
    if len(parent) == 2:
        par = parent[0] + "/"
        # walk up until a listed folder
        chain = par
        assert any(chain.startswith(f) or chain == f for f in folders | {""}), p

import html as _h, glob as _g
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
    t = open(path, encoding="utf-8").read()
    slug = os.path.basename(os.path.dirname(path))
    tab = {"order": int(slug[:2]), "stage": slug[3:], "page": "Workshop/02_folders/" + slug + "/" + os.path.basename(path),
           "title": _txt(re.search(r"<h1>(.*?)</h1>", t).group(1)), "lead": _txt(re.search(r'<p class="lead">(.*?)</p>', t, re.S).group(1)),
           "syntax": _h.unescape(re.sub(r"<[^>]+>", "", re.search(r"<pre[^>]*>(.*?)</pre>", t, re.S).group(1))).split("\n"),
           "levels": []}
    for lv in re.split(r'<div class="level-box"', t)[1:]:
        m = re.search(r'<span[^>]*>Level ([0-9]+) — (.*?)</span>', lv)
        note = re.search(r'<p class="muted"[^>]*>(.*?)</p>', lv)
        L = {"level": int(m.group(1)), "title": _txt(m.group(2)), "confirm": _txt(note.group(1)) if note else "", "groups": []}
        for gp in re.split(r'<div class="pill"', lv)[1:]:
            gm = re.search(r'>([0-9]+) &middot; (.*?)</div>', gp)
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
tabs = [read_tab(p) for p in sorted(_g.glob(os.path.join(PAGES, "[0-9][0-9]_*", "01_*.html")))]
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
manifest = {
  "$schema": "./structure.schema.json",
  "manifestVersion": map_version(),
  "title": "Repository folder structure — web + Android full-stack application",
  "source": "Architecture Flow · Workshop/02_folders/ (11 tab pages) · built by Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py folders",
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
  "neverCommitted": ["build/", ".dart_tool/", "coverage/", "tmp/", "*.log", "*.bak", "*.orig", "*.swp",
                     ".DS_Store", "Thumbs.db", ".env", "key.properties", "*.jks", "*.keystore", ".IDE_Plans/"],
  "placeholders": PLACEHOLDERS,
  "entries": entries,
  "tabs": tabs
}
with open(OUT, "w") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False); f.write("\n")
from collections import Counter
print(len(entries), "entries ·", len(tabs), "tabs ·", len(cps), "checkpoints · without citation:", nocite)
print(len(entries), "entries"); print(Counter(e["stage"] for e in entries)); print(Counter(e["presence"] for e in entries))
