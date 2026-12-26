"""HTML to JSON converter for the Architecture Flow workshop.

You edit only the page files (02_workshop-fullstack/<phase>/<tab>/<page>.json). This tool reads them and writes the copy-ready kit:
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py folders        -> 02_workshop-fullstack/00_other-repo-tools/tools/structure/structure.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py drawdb         -> 02_workshop-fullstack/00_other-repo-tools/tools/drawdb/ (level schemas, engine types, examples; runs the self-test)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py overview       -> 02_workshop-fullstack/00_other-repo-tools/tools/checklists/01_overview/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py requirements   -> 02_workshop-fullstack/00_other-repo-tools/tools/checklists/04_requirements/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py design         -> 02_workshop-fullstack/00_other-repo-tools/tools/checklists/05_design/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py implementation -> 02_workshop-fullstack/00_other-repo-tools/tools/checklists/06_implementation/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py testing        -> 02_workshop-fullstack/00_other-repo-tools/tools/checklists/07_testing/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py review         -> 02_workshop-fullstack/00_other-repo-tools/tools/checklists/08_review/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py agents         -> 02_workshop-fullstack/00_other-repo-tools/tools/checklists/03_agents/NN_<tab>.json
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py workorder      -> 02_workshop-fullstack/00_other-repo-tools/tools/sequence/work-order.json (where to start: every work-order card)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py stage          -> 02_workshop-fullstack/00_other-repo-tools/tools/sequence/implementation-flow-checklist.json (from the Implementation stage flowchart)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py agentfile      -> 02_workshop-fullstack/00_other-repo-tools/tools/AGENTS.md (how an AI agent uses the kit)
  python3 00_workshop-tools/html-to-json-converter/html_to_json.py all            -> every phase above
Each run stops with an error if a page and the kit disagree (checkpoint count or folder tree).
"""
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
# phase name -> (script, settings)
PHASES = {
    "folders":      ("folders.py",   {}),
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
    "stage":        ("stage_checklist.py", {}),  # after implementation: reads its checkpoint text
    "agentfile":    ("agents_file.py", {}),
}
arg = sys.argv[1] if len(sys.argv) > 1 else ""
if arg not in list(PHASES) + ["all"]:
    sys.exit("usage: html_to_json.py " + " | ".join(list(PHASES) + ["all"]))
for name in (PHASES if arg == "all" else [arg]):
    script, settings = PHASES[name]
    print(f"== {name}")
    runpy.run_path(os.path.join(HERE, script), init_globals=settings, run_name="__main__")
