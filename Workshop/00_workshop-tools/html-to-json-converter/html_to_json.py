"""HTML to JSON converter for the Architecture Flow workshop.

You edit only the HTML pages. This tool reads them and writes the same content as JSON:
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py folders        -> Workshop/02_folders/json/structure.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py requirements   -> Workshop/03_requirements/json/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py design         -> Workshop/04_design/json/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py implementation -> Workshop/05_implementation/json/NN_<tab>.json
  python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py all            -> every phase above
Each run stops with an error if the HTML and the JSON disagree (checkpoint count or folder tree).
"""
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
# phase name -> (script, settings)
PHASES = {
    "folders":      ("folders.py",   {}),
    "requirements": ("checklist.py", {"PHASE": "requirements", "PHASE_DIR": "03_requirements", "SHELL_VAR": "REQ_SECONDARY"}),
    "design":       ("checklist.py", {"PHASE": "design",       "PHASE_DIR": "04_design",       "SHELL_VAR": "DESIGN_SECONDARY"}),
    "implementation": ("checklist.py", {"PHASE": "implementation", "PHASE_DIR": "05_implementation", "SHELL_VAR": "IMPL_SECONDARY"}),
    "testing":      ("checklist.py", {"PHASE": "testing",      "PHASE_DIR": "06_testing",      "SHELL_VAR": "TEST_SECONDARY"}),
}
arg = sys.argv[1] if len(sys.argv) > 1 else ""
if arg not in list(PHASES) + ["all"]:
    sys.exit("usage: html_to_json.py " + " | ".join(list(PHASES) + ["all"]))
for name in (PHASES if arg == "all" else [arg]):
    script, settings = PHASES[name]
    print(f"== {name}")
    runpy.run_path(os.path.join(HERE, script), init_globals=settings, run_name="__main__")
