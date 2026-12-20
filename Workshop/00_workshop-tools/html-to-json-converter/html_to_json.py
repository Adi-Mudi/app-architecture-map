"""HTML to JSON converter for the Architecture Flow workshop.

You edit only the HTML pages. This tool reads them and writes the same content as JSON:
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py folders        -> Workshop/00_other-repo-tools/tools/structure/structure.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py drawdb         -> Workshop/00_other-repo-tools/tools/drawdb/ (level schemas, engine types, examples; runs the self-test)
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py overview       -> Workshop/00_other-repo-tools/tools/checklists/overview/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py requirements   -> Workshop/00_other-repo-tools/tools/checklists/requirements/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py design         -> Workshop/00_other-repo-tools/tools/checklists/design/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py implementation -> Workshop/00_other-repo-tools/tools/checklists/implementation/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py testing        -> Workshop/00_other-repo-tools/tools/checklists/testing/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py review         -> Workshop/00_other-repo-tools/tools/checklists/review/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py agents         -> Workshop/00_other-repo-tools/tools/checklists/agents/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py workorder      -> Workshop/00_other-repo-tools/tools/work-order.json (where to start: every work-order card)
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py stage          -> Workshop/00_other-repo-tools/tools/implementation-flow-checklist.json (from the Implementation stage flowchart)
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py all            -> every phase above
Each run stops with an error if the HTML and the JSON disagree (checkpoint count or folder tree).
"""
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
# phase name -> (script, settings)
PHASES = {
    "folders":      ("folders.py",   {}),
    "drawdb":       ("../drawdb-level-schemas/build_drawdb_kit.py", {}),
    "overview":     ("checklist.py", {"PHASE": "overview",     "PHASE_DIR": "01_overview",     "SHELL_VAR": "OVERVIEW_SECONDARY"}),
    "agents":       ("checklist.py", {"PHASE": "agents",       "PHASE_DIR": "03_agents",       "SHELL_VAR": "AGENTS_SECONDARY"}),
    "requirements": ("checklist.py", {"PHASE": "requirements", "PHASE_DIR": "04_requirements", "SHELL_VAR": "REQ_SECONDARY"}),
    "design":       ("checklist.py", {"PHASE": "design",       "PHASE_DIR": "05_design",       "SHELL_VAR": "DESIGN_SECONDARY"}),
    "implementation": ("checklist.py", {"PHASE": "implementation", "PHASE_DIR": "06_implementation", "SHELL_VAR": "IMPL_SECONDARY"}),
    "testing":      ("checklist.py", {"PHASE": "testing",      "PHASE_DIR": "07_testing",      "SHELL_VAR": "TEST_SECONDARY"}),
    "review":       ("checklist.py", {"PHASE": "review",       "PHASE_DIR": "08_review",       "SHELL_VAR": "REVIEW_SECONDARY"}),
    "release":      ("checklist.py", {"PHASE": "release",      "PHASE_DIR": "09_release",      "SHELL_VAR": "RELEASE_SECONDARY"}),
    "maintenance":  ("checklist.py", {"PHASE": "maintenance",  "PHASE_DIR": "10_maintenance",  "SHELL_VAR": "MAINT_SECONDARY"}),
    "workorder":    ("work_order.py", {}),
    "stage":        ("stage_checklist.py", {}),  # after implementation: reads its checkpoint text
}
arg = sys.argv[1] if len(sys.argv) > 1 else ""
if arg not in list(PHASES) + ["all"]:
    sys.exit("usage: html_to_json.py " + " | ".join(list(PHASES) + ["all"]))
for name in (PHASES if arg == "all" else [arg]):
    script, settings = PHASES[name]
    print(f"== {name}")
    runpy.run_path(os.path.join(HERE, script), init_globals=settings, run_name="__main__")
