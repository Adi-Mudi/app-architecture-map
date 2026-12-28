"""HTML to JSON converter for the Architecture Flow workshop.

You edit only the page files (02_workshop-fullstack/<phase>/<tab>/<page>.json). This tool reads them and writes the copy-ready kit:
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py folders        -> 00_other-repo-tools/fullstack/tools/workshop-kit/structure/structure.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py drawdb         -> 00_other-repo-tools/fullstack/tools/workshop-kit/drawdb/ (level schemas, engine types, examples; runs the self-test)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py overview       -> 00_other-repo-tools/fullstack/tools/workshop-kit/checklists/01_overview/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py requirements   -> 00_other-repo-tools/fullstack/tools/workshop-kit/checklists/04_requirements/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py design         -> 00_other-repo-tools/fullstack/tools/workshop-kit/checklists/05_design/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py implementation -> 00_other-repo-tools/fullstack/tools/workshop-kit/checklists/06_implementation/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py testing        -> 00_other-repo-tools/fullstack/tools/workshop-kit/checklists/07_testing/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py review         -> 00_other-repo-tools/fullstack/tools/workshop-kit/checklists/08_review/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py agents         -> 00_other-repo-tools/fullstack/tools/workshop-kit/checklists/03_agents/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py workorder      -> 00_other-repo-tools/fullstack/tools/workshop-kit/sequence/work-order.json (where to start: every work-order card)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py stage          -> 00_other-repo-tools/fullstack/tools/workshop-kit/sequence/implementation-flow-checklist.json (from the Implementation stage flowchart)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py agentfile      -> 00_other-repo-tools/fullstack/tools/workshop-kit/AGENTS.md (how an AI agent uses the kit)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py quant-<phase>  -> the same for the Quant kit in 00_other-repo-tools/quant/tools/workshop-kit/ (quant-folders, quant-overview … quant-decay-retirement, quant-workorder, quant-agentfile)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py all            -> every phase above
Each run stops with an error if a page and the kit disagree (checkpoint count or folder tree).
"""
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
# phase name -> (script, settings)
PHASES = {
    "folders":      ("folders.py",   {}),
    "quant-folders": ("folders.py", {"KIND": "quant"}),
    "drawdb":       ("../drawdb-level-schemas/build_drawdb_kit.py", {}),
    "overview":     ("checklist.py", {"PHASE": "overview",     "PHASE_DIR": "01_overview"}),
    "agents":       ("checklist.py", {"PHASE": "agents",       "PHASE_DIR": "03_agents"}),
    "requirements": ("checklist.py", {"PHASE": "requirements", "PHASE_DIR": "04_requirements"}),
    "design":       ("checklist.py", {"PHASE": "design",       "PHASE_DIR": "05_design"}),
    "implementation": ("checklist.py", {"PHASE": "implementation", "PHASE_DIR": "06_implementation"}),
    "testing":      ("checklist.py", {"PHASE": "testing",      "PHASE_DIR": "07_testing"}),
    "review":       ("checklist.py", {"PHASE": "review",       "PHASE_DIR": "08_review"}),
    "release":      ("checklist.py", {"PHASE": "release",      "PHASE_DIR": "09_release"}),
    "maintenance":  ("checklist.py", {"PHASE": "maintenance",  "PHASE_DIR": "10_maintenance"}),
    "workorder":    ("work_order.py", {}),
    **{f"quant-{p}": ("checklist.py", {"PHASE": p, "PHASE_DIR": d, "KIND": "quant"}) for p, d in [("overview", "01_overview"), ("agents", "03_agents"), ("mandate", "04_mandate"), ("design", "05_design"), ("implementation", "06_implementation"), ("research", "07_research"), ("validation", "08_validation"), ("review", "09_review"), ("release", "10_release"), ("operations", "11_operations-maintenance"), ("decay-retirement", "12_decay-retirement")]},
    "quant-workorder": ("work_order.py", {"KIND": "quant"}),
    "quant-agentfile": ("agents_file.py", {"KIND": "quant"}),
    "stage":        ("stage_checklist.py", {}),  # after implementation: reads its checkpoint text
    "agentfile":    ("agents_file.py", {}),
}
arg = sys.argv[1] if len(sys.argv) > 1 else ""
if arg not in list(PHASES) + ["all"]:
    sys.exit("usage: html_to_json.py " + " | ".join(list(PHASES) + ["all"]))
ROOT = os.path.dirname(os.path.dirname(HERE))
HOME = {"fullstack": "02_workshop-fullstack", "quant": "04_workshop-quant"}
for name in (PHASES if arg == "all" else [arg]):
    script, settings = PHASES[name]
    if arg == "all" and not os.path.isfile(os.path.join(ROOT, HOME[settings.get("KIND", "fullstack")], "menu.json")):
        continue
    print(f"== {name}")
    runpy.run_path(os.path.join(HERE, script), init_globals=settings, run_name="__main__")
