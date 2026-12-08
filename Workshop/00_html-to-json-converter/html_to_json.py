"""HTML to JSON converter for the Architecture Flow workshop.

You edit only the HTML pages. This tool reads them and writes the same content as JSON:
  python3 Workshop/00_html-to-json-converter/html_to_json.py folders   -> Workshop/02_folders/structure.json
  python3 Workshop/00_html-to-json-converter/html_to_json.py design    -> Workshop/04_design/json/NN_<tab>.json
  python3 Workshop/00_html-to-json-converter/html_to_json.py all       -> both
Each run stops with an error if the HTML and the JSON disagree (checkpoint count or folder tree).
"""
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
PHASES = {"folders": "folders.py", "design": "design.py"}
arg = sys.argv[1] if len(sys.argv) > 1 else ""
if arg not in list(PHASES) + ["all"]:
    sys.exit("usage: html_to_json.py " + " | ".join(list(PHASES) + ["all"]))
for name in (PHASES if arg == "all" else [arg]):
    print(f"== {name}")
    runpy.run_path(os.path.join(HERE, PHASES[name]), run_name="__main__")
