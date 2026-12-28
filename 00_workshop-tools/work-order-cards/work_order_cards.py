"""Work-order cards (used ONLY in this repository): writes the "Where to start" card on every primary-tab start page
and on the first page of every multi-page tab. Run: python3 00_workshop-tools/work-order-cards/work_order_cards.py
then html_to_json.py all. The card text (cadence, starts when) is set in this file; exit gate IDs are read from the pages.
One 'Where to start' card per overview / first subtab.
Basis: ETVX (Radice, IBM 1985) entry-task-verification-exit; ISO/IEC/IEEE 24774:2021 process description;
Cooper Stage-Gate; numbered-step procedure rules (Microsoft / Google style guides, Diataxis how-to)."""
import os, re, json, html, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "00_workshop-tools", "pages"))
from pages import html_of, save_html, menu, tab_pages

def shell_tabs(phase):
    return [{"id": t["id"], "label": t["label"], "dir": t["dir"], "pages": tab_pages(t)} for t in menu()["tabs"][phase]]

HAVE = {w: os.path.isfile(os.path.join(ROOT, d, "menu.json")) for w, d in [("fullstack", "02_workshop-fullstack"), ("quant", "04_workshop-quant")]}
TABS = {p["id"]: shell_tabs(p["id"]) for p in menu()["primary"]} if HAVE["fullstack"] else {}
IDRX = re.compile(r'<strong>([0-9]+\.[0-9]+) (?:&middot;|·) ')
def last_id(path):
    ids = IDRX.findall(html_of(path)); return ids[-1] if ids else ""
PILLRX = re.compile(r'<div class="pill"[^>]*>([^<]*)</div>')
def pass_lock_id(path):
    """ID of the '… LOCKED' checkpoint inside the page's 'Pass 1 lock' group (the outline baseline lock)."""
    s = html_of(path)
    for m in PILLRX.finditer(s):
        if "Pass 1 lock" in m.group(1):
            end = s.find("</ul>", m.end())
            for i, t in re.findall(r'<strong>([0-9]+\.[0-9]+) (?:&middot;|·) ([^<]*)</strong>', s[m.end():end]):
                if t.strip().endswith("LOCKED"): return i
    raise KeyError(("no pass 1 lock", path))
def tab(phase, label):
    for t in TABS[phase]:
        if t["label"] == label: return t
    raise KeyError((phase, label))
def page(phase, tablabel, sublabel):
    for p, l in tab(phase, tablabel)["pages"]:
        if l == sublabel: return p
    raise KeyError((phase, tablabel, sublabel))

# row = (work label, gate page or literal done text, cadence, starts-when or None = previous step done)
def T(phase, label, cad, start=None, work=None):
    t = tab(phase, label); gp = t["pages"][-1][0]
    sub = t["pages"][-1][1]
    return (work or label, gp, cad, start, "" if sub.lower() == (work or label).lower() else sub)
def P(phase, tablabel, sub, cad, start=None, work=None):
    return (work or sub, page(phase, tablabel, sub), cad, start, "")
def L(work, done, cad, start=None):  # legacy section with no checkpoint IDs
    return (work, None, cad, start, done)

ONCE, FEAT, REL, PR = "Once per project", "Once per feature", "Once per release", "Every pull request"
def subtab_rows(phase, tablabel, cad=ONCE, overrides=None):
    overrides = overrides or {}
    rows = []
    for p, l in tab(phase, tablabel)["pages"]:
        c, s = overrides.get(l, (cad, None)); rows.append((l, p, c, s, ""))
    return rows

CARDS = []
def card(host, scope, title, entry, rows): CARDS.append(dict(host=host, scope=scope, title=title, entry=entry, rows=rows))

if HAVE["fullstack"]:
    # ---------- map: the ten primary tabs ----------
    card("02_workshop-fullstack/01_overview/01_overall-flow/01_full-sequence.json", "map", "Where to start — the ten primary tabs in work order",
         "a new project is named; for a later release the loop restarts at step 6",
         [("Overview", "02_workshop-fullstack/01_overview/02_app-architecture/01_app-architecture.json", ONCE, None, "App Architecture"),
          T("folders", "Folder Lock", ONCE, work="Folders"),
          T("agents", "Agents Lock", "Once per project, before the first agent task", "Folders › Overview exit ticked", work="Agents"),
          T("requirements", "Handoff Checklist", "Foundations once per project; Feature Spec and Handoff Checklist once per feature", "Step 1 exit ticked; need, scope and stakeholders named", work="Requirements"),
          T("design", "Design Gate", ONCE, "Requirements foundations baselined (Requirements steps 1–8)", work="Design"),
          T("implementation", "Build Gate", "Iteration 0 once per project; build tabs once per feature", "Design Gate exit ticked and Requirements › Documentation › Handoff exit ticked", work="Implementation"),
          T("testing", "Testing Gate", REL, "Implementation Exit Gate ticked for the release scope", work="Testing"),
          T("review", "Review Gate", REL, "Testing Gate exit ticked", work="Review"),
          T("release", "Release Gate", REL, "Review Gate exit ticked: Go or Go with conditions", work="Release"),
          T("maintenance", "Maintenance Gate", "Continuous after go-live; the gate returns every month", "Release Gate exit ticked; the app is live", work="Maintenance")])

    # ---------- phase cards ----------
    fo = [T("folders", "Overview", ONCE)] + [T("folders", "Agents", ONCE, "Step 1 exit ticked")] + \
         [T("folders", x, "Once per project, when its stage starts", "Step 1 exit ticked and the stage starts") for x in
          ["Requirements", "Design", "Implementation", "Testing", "Review", "Release", "Maintenance"]] + \
         [T("folders", "Restructure", "Only when an existing repository moves into this structure", "Exits ticked for step 1, step 2 and every stage that has started"),
          T("folders", "Folder Lock", "Once per project; checked again when a stage starts", "Exits ticked for step 1, step 2 and every stage that has started; step 10 exit ticked when it was used")]
    card("02_workshop-fullstack/02_folders/01_overview/01_overview.json", "phase", "Where to start — Folders work order", "Overview primary tab exit ticked (map step 1)", fo)

    card("01_workshop-shared/03_agents/01_overview/01_agents-overview.json", "phase", "Where to start — Agents work order", "Folders › Overview exit ticked",
         [T("agents", "Overview", ONCE), T("agents", "Tool Selection & Terms", ONCE), T("agents", "Rule Files", ONCE),
          T("agents", "Permissions & Sandbox", ONCE), T("agents", "Prompting & Context", "Set once; applied on every agent task"),
          T("agents", "Reviewing AI Output", "Set once; applied on every pull request with AI-written code"),
          T("agents", "Mistakes & Guards", "Set once; one register entry and one guard test per repeated mistake"),
          T("agents", "Agents per Phase", "Once per phase, before agents work in it"), T("agents", "Agents Lock", ONCE)])

    D = "Documentation"
    card("02_workshop-fullstack/04_requirements/01_overview/01_requirements-overview.json", "phase", "Where to start — Requirements work order (work order differs from tab order)",
         "Overview primary tab exit ticked; initial need, scope and stakeholders named",
         [T("requirements", "Overview", ONCE),
          P("requirements", D, "Glossary", "Once per project; extended per feature", work="Documentation › Glossary"),
          P("requirements", D, "Domain Model", ONCE, work="Documentation › Domain Model"),
          T("requirements", "Non-functional Requirements", ONCE), T("requirements", "Interface Requirements", ONCE),
          T("requirements", "Design Constraints", ONCE), T("requirements", "Security", ONCE), T("requirements", "Test Plan", ONCE),
          P("requirements", D, "Handoff", ONCE, "Design Gate exit ticked (Design primary tab)", work="Documentation › Handoff"),
          P("requirements", D, "Feature Inventory", "Once per project; one row per new feature", work="Documentation › Feature Inventory"),
          P("requirements", D, "Component Inventory", "Once per project; one row per new component", work="Documentation › Component Inventory"),
          P("requirements", D, "Feature-Comp Map", "Once per project; updated per feature", work="Documentation › Feature-Comp Map"),
          P("requirements", D, "Traceability", "One row per requirement before the first build", work="Documentation › Traceability"),
          T("requirements", "Feature Spec", FEAT), T("requirements", "Handoff Checklist", FEAT),
          P("requirements", D, "Issues & Gate", FEAT, work="Documentation › Issues & Gate"),
          P("requirements", D, "User Docs", REL, "Release scope fixed, before staging", work="Documentation › User Docs")])

    DR = []
    for t in TABS["design"]:
        if t["label"] == "System Architecture":
            DR.append(P("design", "System Architecture", "Decisions", ONCE, work="System Architecture baseline (Context, Containers, Decisions)")); continue
        if t["label"] == "Design Gate":
            DR.append(T("design", "System Architecture", ONCE, work="System Architecture Quality & risks and Lock"))
        DR.append(T("design", t["label"], ONCE))
    card("02_workshop-fullstack/05_design/01_overview/01_design-overview.json", "phase", "Where to start — Design work order (tab order = work order; System Architecture Quality & risks and Lock finalised before the Design Gate)",
         "Requirements foundations baselined (Requirements steps 1–8)", DR)

    IM = "02_workshop-fullstack/06_implementation/01_overview/01_phase-map.json"
    card(IM, "phase", "Where to start — Implementation work order", "Design Gate exit ticked and Requirements › Documentation › Handoff exit ticked",
         [T("implementation", "Overview", "Once per project; 6 start points before the Stack, every other point before the first feature"), T("implementation", "Stack", ONCE, "The 6 start points of the Overview Gate ticked, build plan signed last"),
          T("implementation", "Source & Branching", "Once per project, before the first code is pushed"), T("implementation", "Foundation", ONCE),
          T("implementation", "Coding Standards & Review", "Set once; applied on every pull request"),
          T("implementation", "Secure Build & Supply Chain", "Set once; runs on every build", "Step 5 exit ticked"),
          P("implementation", "Build Order", "Agent Tasks", FEAT, "Step 1, step 5 and step 6 exits ticked and the feature's Handoff Checklist approved", work="Build Order › Agent Tasks"),
          T("implementation", "Contract Build", FEAT), T("implementation", "DB Build", FEAT, "Contract Build › Level 4 exit ticked"), T("implementation", "BE Build", FEAT),
          T("implementation", "FE Build", FEAT, "Step 10 exit ticked, or step 8 exit ticked when the front end runs on the mock"),
          T("implementation", "Contract Verification", FEAT, "Step 8 and step 11 exits ticked for the feature"),
          P("implementation", "Build Order", "Per-feature Checklist", FEAT, "Step 12 exit ticked", work="Build Order › Per-feature Checklist"),
          T("implementation", "Build Gate", "Definition of Done once per feature; exit gate once per release", "Step 13 exit ticked")])

    TS = "02_workshop-fullstack/07_testing/01_overview/01_phase-map-boundary.json"
    card(TS, "phase", "Where to start — Testing work order", "Implementation Exit Gate ticked for the release scope",
         [T("testing", t["label"], REL) for t in TABS["testing"][:11]] +
         [T("testing", "Defects & Reporting", "From the first test run to the end of the release", "First test run in step 5"),
          T("testing", "Testing Gate", REL, "Steps 1–12 exits ticked")])

    def legacy(sec, title, entry, rows): card(sec, "phase", title, entry, rows)
    card("02_workshop-fullstack/08_review/01_overview/01_phase-map-boundary.json", "phase", "Where to start — Review work order", "Testing Gate exit ticked: Go or Go with conditions",
         [T("review", "Overview", REL), T("review", "Review Management", REL, None),
          T("review", "Code Review", REL, "Review plan exit ticked"), T("review", "Security Review", REL, "Review plan exit ticked; may run alongside step 3"),
          T("review", "Merge Approval", REL, "Review plan exit ticked; may run alongside steps 3 and 4"),
          T("review", "Configuration Audit", REL, "Steps 3, 4 and 5 exits ticked"), T("review", "Review Gate", REL, "Steps 1–6 exits ticked")])
    card("02_workshop-fullstack/09_release/01_overview/01_phase-map-boundary.json", "phase", "Where to start — Release work order", "Review Gate exit ticked: Go or Go with conditions",
         [T("release", "Overview", REL),
          T("release", "Change Management", REL, "Step 1 exit ticked; its last group closes after the watch window"),
          T("release", "Environments", "Once per project; readiness group every release", "Step 1 exit ticked"),
          T("release", "Env Setup", ONCE),
          T("release", "Deployment", "Plan once per project; database release every release"),
          T("release", "Deploy", REL, "Step 5 plan exit ticked; production run only after the go decision in step 8"),
          T("release", "Rollback Plan", REL, "Staging run of step 6 complete"),
          T("release", "Release Checklist", REL, "Step 7 exit ticked"),
          T("release", "Store Release", REL, "Step 6 release build exit ticked; may run alongside steps 7 and 8"),
          T("release", "Rollout & Watch", REL, "Go decision recorded in step 8 and production run of step 6 complete"),
          T("release", "Release Gate", REL, "Steps 1–10 exits ticked")])
    card("02_workshop-fullstack/10_maintenance/01_overview/01_phase-map-boundary.json", "phase", "Where to start — Maintenance work order", "Release Gate exit ticked; the app is live with monitoring on",
         [T("maintenance", "Overview", "Once, at go-live"),
          T("maintenance", "Monitor Setup", "Once, at go-live; again when a live part is added"),
          T("maintenance", "Monitoring", "Every month after go-live", "Step 2 exit ticked"),
          T("maintenance", "Incident Management", "Every incident", "Step 1 exit ticked and an incident is declared"),
          T("maintenance", "Troubleshooting", "Every incident or defect whose cause is not yet known", "Step 4 users made safe, or a defect or user report needs a cause"),
          T("maintenance", "Support & Feedback", "Every month after go-live", "Step 1 exit ticked"),
          T("maintenance", "Patch Management", "Every month after go-live", "Step 1 exit ticked"),
          T("maintenance", "Backup & Restore", "Every month; restore drill every 90 days", "Step 2 exit ticked"),
          T("maintenance", "Contract Monitoring", "Every month after go-live", "Step 2 exit ticked"),
          T("maintenance", "Service Review", "Every month after go-live", "Exits of steps 3 to 9 ticked for the month"),
          T("maintenance", "Retirement", "Every retirement", "A service review chose to retire a feature or the app"),
          T("maintenance", "Maintenance Gate", "Every month after go-live", "Exits of steps 3 to 10 ticked for the month")])

    # ---------- tab cards: secondary overviews + first subtab of tabs without one ----------
    for phase in ["agents", "requirements", "design", "implementation", "testing", "review", "release", "maintenance"]:
        for t in TABS[phase]:
            if len(t["pages"]) < 2: continue
            host = t["pages"][0][0]
            if phase == "requirements" and t["label"] == D:
                rows = [P(phase, D, x, c, s) for x, c, s in [
                    ("Glossary", "Once per project; extended per feature", "Requirements Overview exit ticked"),
                    ("Domain Model", ONCE, None),
                    ("Handoff", ONCE, "Design Gate exit ticked"),
                    ("Feature Inventory", "Once per project; one row per new feature", None),
                    ("Component Inventory", "Once per project; one row per new component", None),
                    ("Feature-Comp Map", "Once per project; updated per feature", None),
                    ("Traceability", "One row per requirement before the first build", None),
                    ("Issues & Gate", FEAT, "The feature's Handoff Checklist approved"),
                    ("User Docs", REL, "Release scope fixed, before staging")]]
                card(host, "tab", "Where to start — Documentation work order (work order differs from subtab order)",
                     "Requirements Overview exit ticked", rows); continue
            cad = {"implementation": FEAT, "testing": REL, "review": REL, "release": REL, "maintenance": "Every month after go-live"}.get(phase, ONCE)
            if phase == "implementation" and t["label"] in ("Overview", "Stack", "Foundation", "Source & Branching", "Coding Standards & Review", "Secure Build & Supply Chain"):
                cad = ONCE
            if phase == "requirements" and t["label"] in ("Feature Spec", "Handoff Checklist"):
                cad = FEAT
            ov = {}
            if t["label"] == "Build Order":
                ov = {"A/B experiments": ("Per feature, only when its launch is an A/B test", None)}
            if t["label"] == "Database":
                ov = {"Inputs · Path A": ("Once per project, only if Path A (direct) is chosen at 1.1", "Step 1 exit ticked; Path A chosen, so step 3 is skipped"),
                      "Inputs · Path B": ("Once per project, only if Path B (with requirements) is chosen at 1.1", "Step 1 exit ticked; Path B chosen, so step 2 is skipped"),
                      "Requirements Coverage": (ONCE, "Step 2 or step 3 exit ticked")}
            if t["label"] == "Database":
                pg = dict((l, p) for p, l in t["pages"])
                A1 = ("Once per project, only if Path A (direct) is chosen at 1.1", "Once per project, only if Path B (with requirements) is chosen at 1.1")
                rows = [("Overview", pg["Overview"], ONCE, None, ""),
                    ("Inputs · Path A — pass 1: outline inputs (scope, entities, owners)", pg["Inputs · Path A"], A1[0], "Step 1 exit ticked; Path A chosen, so step 3 is skipped", "", 1),
                    ("Inputs · Path B — pass 1: outline inputs (scope, entities, owners)", pg["Inputs · Path B"], A1[1], "Step 1 exit ticked; Path B chosen, so step 2 is skipped", "", 1),
                    ("Tools", pg["Tools"], ONCE, "Step 2 or step 3 pass 1 lock ticked", ""),
                    ("Requirements Coverage — pass 1: entity level", pg["Requirements Coverage"], ONCE, None, "", 1),
                    ("Select — pass 1: modelling conventions", pg["Select"], ONCE, None, "", 1),
                    ("Conceptual — pass 1: outline (subject areas, main entities)", pg["Conceptual"], ONCE, None, "", 1),
                    ("Governance & Security — pass 1: entity-level policy", pg["Governance & Security"], ONCE, None, "", 1),
                    ("Operations & Resilience — pass 1: targets and topology", pg["Operations & Resilience"], ONCE, None, "", 1),
                    ("Migrations — pass 1: strategy (outline baseline complete)", pg["Migrations"], ONCE, None, "", 1),
                    ("Inputs · Path A — pass 2: detail inputs", pg["Inputs · Path A"], A1[0], "Step 10 pass 1 lock ticked; Path A chosen, so step 12 is skipped", ""),
                    ("Inputs · Path B — pass 2: detail inputs", pg["Inputs · Path B"], A1[1], "Step 10 pass 1 lock ticked; Path B chosen, so step 11 is skipped", ""),
                    ("Conceptual — pass 2: full entity model", pg["Conceptual"], ONCE, "Step 11 or step 12 exit ticked", ""),
                    ("Select — pass 2: engine-bound conventions (engine chosen after the conceptual model)", pg["Select"], ONCE, None, ""),
                    ("Logical — pass 1: key-based", pg["Logical"], ONCE, None, "", 1),
                    ("Requirements Coverage — pass 2: field level", pg["Requirements Coverage"], ONCE, "Step 15 pass 1 lock ticked; runs alongside step 17", ""),
                    ("Logical — pass 2: fully attributed", pg["Logical"], ONCE, "Step 15 pass 1 lock ticked; exit only after step 16 exit ticked", ""),
                    ("Physical — pass 1: transformation", pg["Physical"], ONCE, "Step 17 exit ticked", "", 1),
                    ("Physical — pass 2: tuned", pg["Physical"], ONCE, None, ""),
                    ("Governance & Security — pass 2: column-level controls", pg["Governance & Security"], ONCE, None, ""),
                    ("Operations & Resilience — pass 2: mechanisms", pg["Operations & Resilience"], ONCE, None, ""),
                    ("Migrations — pass 2: pipeline and safe change", pg["Migrations"], ONCE, None, ""),
                    ("Verification", pg["Verification"], ONCE, None, ""),
                    ("Data pipelines — pass 1: data contracts, freshness and extraction", pg["Data pipelines"], "Once per project, only when data moves into reports, analytics tables or exports", None, "", 1),
                    ("Data pipelines — pass 2: runs, quality checks and operations", pg["Data pipelines"], "Once per project, only when data moves into reports, analytics tables or exports", None, ""),
                    ("Schema Lock", pg["Schema Lock"], ONCE, None, "")]
                card(host, "tab", "Where to start — Database work order: every pass 1 (outline) is locked before its pass 2 (detail) starts (work order differs from subtab order)",
                     "Design Overview exit ticked; the previous Design tab locked", rows); continue
            if t["label"] == "Contract":
                pg = dict((l, p) for p, l in t["pages"])
                SEL = "Once per project, only if Stage 0 selects this stage"
                outl = {"4 · Stage 1 · External API": "API profile (style, audience, endpoint outline)", "4 · Stage 2 · Internal Layers": "layer map",
                        "4 · Stage 3 · Inter-service": "link map", "4 · Stage 4 · Async & Events": "event catalog",
                        "4 · Stage 5 · Third-party": "vendor map", "4 · Stage 6 · Component": "component inventory"}
                rows = [("1 · Overview", pg["1 · Overview"], ONCE, None, ""), ("2 · Inputs", pg["2 · Inputs"], ONCE, None, ""), ("2 · Tools", pg["2 · Tools"], ONCE, None, ""),
                        ("3 · Stage 0 · Kind of talk", pg["3 · Stage 0 · Kind of talk"], ONCE, None, "")]
                for k, (st, what) in enumerate(outl.items()):
                    rows.append((f"{st} — pass 1: {what}", pg[st], SEL, "Step 4 exit ticked" if k == 0 else None, "", 1))
                for k, st in enumerate(outl):
                    rows.append((f"{st} — pass 2: detail", pg[st], SEL, "Step 10 pass 1 lock ticked (or the stage skipped at Stage 0)" if k == 0 else None, ""))
                rows += [("5 · Governance & Evolution", pg["5 · Governance & Evolution"], ONCE, None, ""), ("6 · Contract Lock", pg["6 · Contract Lock"], ONCE, None, "")]
                card(host, "tab", "Where to start — Contract work order: the tab numbers 1–6 are the tab groups (Inputs and Tools both belong to group 2); tab group 4 runs pass 1 (outline) of every chosen stage, then pass 2 (detail) of each",
                     "Design Overview exit ticked; the previous Design tab locked", rows); continue
            if t["label"] == "System Architecture":
                pg = dict((l, p) for p, l in t["pages"])
                two = [k for k in pg if k not in ("Overview", "Tools", "Lock")]
                ol = dict(zip(two, ["system, actors, externals and boundary", "container list, data owners and edges", "decision list and the 8 mandatory decisions", "top quality goals and top risks", "isolation model per store, tenant context and tier limits"]))
                rows = [("Overview", pg["Overview"], ONCE, None, ""), ("Tools", pg["Tools"], ONCE, "Step 1 exit ticked", "")]
                for k, st in enumerate(two):
                    rows.append((f"{st} — pass 1: {ol[st]}", pg[st], ONCE, "Step 2 exit ticked" if k == 0 else None, "", 1))
                for k, st in enumerate(two):
                    rows.append((f"{st} — pass 2: detail", pg[st], ONCE, f"Step {2 + len(two)} pass 1 lock ticked" if k == 0 else None, ""))
                rows.append(("Lock", pg["Lock"], ONCE, None, ""))
                card(host, "tab", "Where to start — System Architecture work order: every subtab's pass 1 (outline) is locked before any pass 2 (detail) starts (work order differs from subtab order)",
                     "Design Overview exit ticked; the previous Design tab locked", rows); continue
            if t["label"] == "Back End":
                pg = dict((l, p) for p, l in t["pages"])
                two = [k for k in pg if k not in ("Overview", "Inputs", "Tools", "Output & gate")]
                hl = {k: v for k, v in zip(two, ["layer count, rules and slices", "scope, consumers, style and resource outline",
                      "transaction, concurrency, query and cache strategy", "async inventory, tool and queues", "auth method and authorisation model",
                      "integration inventory and ownership", "sources, permission, fetch method ladder and tools", "error model and logging standard", "configuration and process model", "model, data sent, limits and fallback", "engine, index fields, language and ranking rules"])}
                rows = [("Overview", pg["Overview"], ONCE, None, ""), ("Inputs", pg["Inputs"], ONCE, None, ""), ("Tools", pg["Tools"], ONCE, None, "")]
                for k, st in enumerate(two):
                    rows.append((f"{st} — pass 1: {hl[st]}", pg[st], ONCE, "Step 3 exit ticked" if k == 0 else None, "", 1))
                for k, st in enumerate(two):
                    rows.append((f"{st} — pass 2: detailed design", pg[st], ONCE, f"Step {3 + len(two)} pass 1 lock ticked" if k == 0 else None, ""))
                rows.append(("Output & gate", pg["Output & gate"], ONCE, None, ""))
                card(host, "tab", "Where to start — Back End work order: every subtab's pass 1 (outline design) is locked before any pass 2 (detailed design) starts (work order differs from subtab order)",
                     "Design Overview exit ticked; the previous Design tab locked", rows); continue
            if t["label"] == "Build Gate":
                ov = {"Definition of Done": (FEAT, None), "Feature evidence": (FEAT, None), "Implementation Exit Gate": (REL, "Step 2 exit ticked for every feature in the release")}
            if t["label"] == "Mistakes & Guards":
                ov = {"Mistake register": ("Set once; one entry per repeated mistake", None)}
            rows = subtab_rows(phase, t["label"], cad, ov)
            title = f"Where to start — {t['label']} work order"
            entry = {"design": "Design Overview exit ticked; the previous Design tab locked",
                     "implementation": "Implementation Overview exit ticked", "testing": "Testing Overview exit ticked", "review": "Review Overview exit ticked", "release": "Release Overview exit ticked", "maintenance": "Maintenance Overview exit ticked",
                     "agents": "Agents Overview exit ticked", "requirements": "Requirements Overview exit ticked"}[phase]
            if t["label"] == "Overview": entry = {"implementation": "Design Gate exit ticked", "testing": "Implementation Exit Gate ticked for the release scope", "review": "Testing Gate exit ticked", "release": "Review Gate exit ticked", "maintenance": "Release Gate exit ticked"}[phase]
            if t["label"] == "Feature Spec": entry = "Design Gate exit ticked and Documentation › Traceability exit ticked"
            if phase == "implementation" and cad == FEAT and t["label"] not in ("Build Order",): entry = "Build Order › Agent Tasks exit ticked for the feature"
            if phase == "implementation": entry = {"Stack": "The 6 start points of the Overview Gate ticked, build plan signed last", "Source & Branching": "Stack Lock ticked", "Foundation": "Source Lock ticked",
                "Coding Standards & Review": "Walking Skeleton & Foundation Lock ticked", "Secure Build & Supply Chain": "Code Quality Gate ticked",
                "Build Order": "Overview Gate, Source Lock, Code Quality Gate, Supply Chain Lock and AI build gate ticked",
                "FE Build": "BE Build exit ticked for the feature, or Contract Build exit ticked when the front end runs on the mock"}.get(t["label"], entry)
            if t["label"] == "Contract Verification": entry = "FE Build exit ticked for the feature"
            if t["label"] == "Build Gate": entry = "Contract Verification exit ticked for the feature"
            card(host, "tab", title, entry, rows)

    ov_rows = subtab_rows("overview", "Overall Flow", "Once per project", {
        "Adding a Feature Later": ("Only when a feature is added after a release", "A new feature is requested after go-live"),
        "Adding a Library or Framework": ("Every time an outside library, framework, plugin, SDK or tool is added", "A need for an outside library is named")})
    card("02_workshop-fullstack/01_overview/01_overall-flow/01_full-sequence.json", "tab", "Where to start — Overall Flow charts in reading order",
         "a new project is named", ov_rows)

    # ---------- Quant workshop: cards built from its own menu ----------
if HAVE["quant"]:
    QM = menu("quant")
    QTABS = {p["id"]: [{"id": t["id"], "label": t["label"], "dir": t["dir"], "pages": tab_pages(t)} for t in QM["tabs"][p["id"]]] for p in QM["primary"]}
    QCAD = {"overview": "Once per platform", "folders": "Once per platform", "agents": "Once per platform", "mandate": "Once per platform; mandate and spec once per strategy",
            "design": "Once per platform", "implementation": "Once per platform; strategy build once per strategy", "research": "Once per strategy; trials logged on every run", "validation": "Once per release",
            "review": "Once per release", "release": "Once per release", "operations": "Every trading day; gate every month", "decay-retirement": "Every 7 days per live strategy; retirement once per strategy"}
    QENTRY = {"overview": "a new quant platform is named", "folders": "Overview exit ticked", "mandate": "Agents Lock ticked",
              "design": "Mandate & Spec baseline tagged", "implementation": "Design Gate passed", "research": "Implementation Exit Gate ticked and Mandate & Spec approved for the strategy", "validation": "Research Gate ticked for the strategy",
              "review": "Validation Gate says go", "release": "Review Gate says go", "operations": "First Release Gate closed", "decay-retirement": "First Release Gate closed"}
    QSTART = {("release", "Deploy"): "Step 4 exit ticked; production run only after the go decision in step 7",
              ("release", "Rollback & Unwind"): "Staging run of step 5 complete",
              ("release", "Capital Ramp"): "Go decision recorded in step 7 and production run of step 5 complete"}
    def QT(t, cad, start=None):
        gp, sub = t["pages"][-1]
        return (t["label"], gp, cad, start, "" if sub.lower() == t["label"].lower() else sub)
    card(QM["primary"][0]["path"], "map", "Where to start — the primary tabs in work order", "a new quant platform is named",
         [QT([t for t in QTABS[p["id"]] if last_id(t["pages"][-1][0])][-1], QCAD[p["id"]], None) for p in QM["primary"]])
    for p in QM["primary"]:
        if p["id"] == "overview" or p["path"].startswith("01_workshop-shared/"): continue
        card(p["path"], "phase", f"Where to start — {p['label']} work order", QENTRY[p["id"]], [QT(t, QCAD[p["id"]], QSTART.get((p["id"], t["label"]))) for t in QTABS[p["id"]]])
    for p in QM["primary"]:
        for t in QTABS[p["id"]]:
            if len(t["pages"]) < 2 or t["dir"].startswith("01_workshop-shared/"): continue
            card(t["pages"][0][0], "tab", f"Where to start — {t['label']} subtabs in order", f"{t['label']} entry met",
                 [(l, pg, QCAD[p["id"]], None, "") for pg, l in t["pages"]])

# ---------- render ----------
def esc(x): return html.escape(x, quote=False)
BASIS = ("Basis: ETVX entry · task · verification · exit (Radice, IBM Systems Journal 1985) · ISO/IEC/IEEE 24774:2021 process description "
         "(purpose, outcomes, inputs, outputs) · Stage-Gate entry and exit criteria (Cooper) · numbered-step procedure rules "
         "(Microsoft Writing Style Guide, Google developer documentation style guide, Diátaxis how-to guides).")
def render(c):
    rows = []
    for n, row in enumerate(c["rows"], 1):
        work, gp, cad, start, sub = row[:5]; lock = len(row) > 5
        prev_lock = n > 1 and len(c["rows"][n - 2]) > 5
        if start is None: start = c["entry"] if n == 1 else (f"Step {n-1} pass 1 lock ticked" if prev_lock else f"Step {n-1} exit ticked")
        start = start[0].upper() + start[1:]
        if gp and lock:
            gid = pass_lock_id(gp); done = f"Pass 1 lock {gid} ticked"; ref = gp
        elif gp:
            gid = last_id(gp)
            if not gid: done = "Chart read; the page holds no checkpoints"
            elif sub.endswith(("Gate", "Lock", "gate")): done = f"{sub} {gid} ticked"
            else: done = f"{sub} exit {gid} ticked".strip()
            done = done[0].upper() + done[1:]; ref = gp
        else:
            gid = ""; done = sub; ref = ""
        first = ' <span class="pill pill-green">Start here</span>' if n == 1 else ""
        rows.append(f'<tr data-step="{n}" data-ref="{esc(ref)}" data-gate="{gid}"><td>{n}{first}</td><td>{esc(work)}</td>'
                    f'<td>{esc(cad)}</td><td>{esc(start)}</td><td>{esc(done)}</td></tr>')
    return (f'<!-- work-order:start -->\n  <div class="card card-accent-green work-order" data-work-order="{c["scope"]}" style="margin-bottom:1.25rem;overflow-x:auto;">'
            f'<div class="pill pill-green">Work order</div><h4>{esc(c["title"])}</h4>'
            f'<p style="font-size:.84rem;color:var(--fg-muted);margin:0 0 .6rem;">Before step 1: {esc(c["entry"][0].upper() + c["entry"][1:])}. A step starts only when its entry is met and is done only when its exit gate is ticked (entry → task → verification → exit).</p>'
            f'<table class="layer-table"><thead><tr><th>Step</th><th>Work</th><th>Cadence</th><th>Starts when</th><th>Done when</th></tr></thead><tbody>'
            + "".join(rows) + f'</tbody></table><p style="font-size:.78rem;color:var(--fg-muted);margin:.6rem 0 0;">{esc(BASIS)}</p></div>\n  <!-- work-order:end -->')

def insert(host, block):
    path, _, sec = host.partition("#")
    s = html_of(path)
    region_start = 0; region_end = len(s)
    if sec:
        region_start = s.index(f'id="{sec}"'); region_end = s.index("</section>", region_start)
    region = s[region_start:region_end]
    region = re.sub(r"\n?\s*<!-- work-order:start -->.*?<!-- work-order:end -->", "", region, flags=re.S)
    m = re.search(r"<!-- flowcharts:end -->", region) or re.search(r'<p class="lead"[^>]*>.*?</p>', region, re.S) or re.search(r"<h1[^>]*>.*?</h1>", region, re.S)
    region = region[:m.end()] + "\n  " + block + region[m.end():]
    s = s[:region_start] + region + s[region_end:]
    save_html(path, s)

if __name__ == "__main__":
    hosts = {}
    for c in CARDS: hosts.setdefault(c["host"], []).append(render(c))
    for h, blocks in hosts.items(): insert(h, "\n  ".join(blocks))
    print(len(CARDS), "cards on", len(hosts), "pages ·", sum(len(c["rows"]) for c in CARDS), "steps")
