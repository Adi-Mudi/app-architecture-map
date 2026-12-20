"""Implementation stage flowchart -> tools/implementation-checklist.json (+ schema).
The chart (Workshop/00_flowcharts/06_implementation/01_overview/01_phase-map.html) holds the steps and, per step, the page and ID
of each checkpoint. Title, pass condition and citation are read from that page's checklist, so no checkpoint text is written twice.
Stops when a checkpoint does not exist, its title differs from the chart, or a step waits for a later step."""
import os, re, json, html, sys, glob
WS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(WS, "00_workshop-tools"))
from map_version import map_version
KIT = os.path.join(WS, "00_other-repo-tools", "tools")
CHART = "Workshop/00_flowcharts/06_implementation/01_overview/01_phase-map.html"
text = open(os.path.join(WS, "..", CHART), encoding="utf-8").read()
known = {}
for f in sorted(glob.glob(os.path.join(KIT, "checklists", "implementation", "[0-9]*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for s in d["subtabs"]:
        for lv in s["levels"]:
            for g in lv["groups"]:
                for c in g["checkpoints"]: known[f"{s['page']}#{c['id']}"] = (f"{d['tab']['label']} › {s['label']}", c)
norm = lambda x: re.sub(r"\s+", " ", x).replace("’", "'").upper().strip()

CHECK = r'<g data-check="([^"]+)"( data-own-label)?><text[^>]*>(.*?)</text>'  # data-own-label: the chart uses a plainer label than the title

def checks(part):
    out = []
    assert part.count("data-check=") == len(re.findall(CHECK, part)), "a checkpoint line of the chart cannot be read"
    for key, own, label in re.findall(CHECK, part):
        assert key in known, f"chart names a checkpoint that does not exist: {key}"
        where, c = known[key]; shown = norm(html.unescape(label)[2:])
        assert own or norm(c["title"]).startswith(shown), f"{key}: chart says {shown!r}, the page says {c['title']!r}"
        out.append({"page": key.split("#")[0], "where": where, "id": c["id"], "title": c["title"], "condition": c["condition"], "citation": c["citation"]})
    assert out, "step without checkpoints"
    return out

A = lambda tag, name: html.unescape(re.search(name + r'="([^"]*)"', tag).group(1))
body, every = text.split('<g data-every="pull request">')
stages = []; seen = []
for chunk in re.split(r'(?=<g data-stage=")', body)[1:]:
    steps = []
    for part in re.split(r'(?=<g data-step=")', chunk)[1:]:
        tag = part[:part.index(">") + 1]; n = int(A(tag, "data-step")); after = [int(x) for x in A(tag, "data-after").split()]
        assert n == len(seen) + 1 and all(a in seen for a in after), f"step {n}: wrong order or waits for a later step"
        seen.append(n)
        steps.append({"step": n, "startsAfter": after, "implement": A(tag, "data-work"), "build": A(tag, "data-build"), "checkpoints": checks(part)})
    stages.append({"stage": A(chunk[:chunk.index(">") + 1], "data-stage"), "cadence": A(chunk[:chunk.index(">") + 1], "data-cadence"), "steps": steps})
pr = checks(every)
doc = {"$schema": "./implementation-checklist.schema.json", "checklistVersion": map_version(),
       "title": "Implementation stage — implement one step, pass its checkpoint, then start the next step",
       "source": f"Architecture Flow · {CHART} · built by Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py stage",
       "rule": "A step starts when every step in startsAfter has passed. A step passes when each of its checkpoints is pass, or n/a with a reason. A fail is fixed inside the same step and checked again.",
       "stepCount": len(seen), "checkpointCount": len(pr) + sum(len(s["checkpoints"]) for g in stages for s in g["steps"]),
       "everyPullRequest": pr, "stages": stages}
base = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "checklist.schema.template.json"), encoding="utf-8"))["$defs"]["checkpoint"]
cp = json.loads(json.dumps(base)); cp["required"] = ["page", "where", "id", "title", "condition", "citation"]
cp["properties"] = {"page": {"type": "string", "pattern": "^Workshop/06_implementation/.+\\.html$"}, **cp["properties"]}
obj = lambda props, opt=(): {"type": "object", "additionalProperties": False, "required": [k for k in props if k not in opt], "properties": props}
T = {"$ref": "#/$defs/text"}; CP = {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/checkpoint"}}
step = obj({"step": {"type": "integer", "minimum": 1}, "startsAfter": {"type": "array", "uniqueItems": True, "items": {"type": "integer", "minimum": 1}}, "implement": T, "build": T, "checkpoints": CP})
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "implementation-checklist.schema.json", "title": "Implementation stage checklist",
          **obj({"$schema": {"type": "string"}, "checklistVersion": {"type": "string", "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"},
                 "tailoredFrom": {"description": "Project copies only: the checklistVersion this copy was taken from.", "type": "string", "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"},
                 "feature": {"description": "Project copies only: the feature ID, in the copy made for one feature.", "type": "string", "minLength": 1},
                 "title": T, "source": T, "rule": T, "stepCount": {"type": "integer", "minimum": 1}, "checkpointCount": {"type": "integer", "minimum": 1},
                 "everyPullRequest": CP, "stages": {"type": "array", "minItems": 1, "items": obj({"stage": {"enum": ["once", "feature", "release"]}, "cadence": T,
                 "steps": {"type": "array", "minItems": 1, "items": step}})}}, ("tailoredFrom", "feature")),
          "$defs": {"text": {"type": "string", "minLength": 1}, "checkpoint": cp}}
for name, data in (("implementation-checklist.json", doc), ("implementation-checklist.schema.json", schema)):
    with open(os.path.join(KIT, name), "w", encoding="utf-8") as fh: json.dump(data, fh, indent=2, ensure_ascii=False); fh.write("\n")
print(f"{doc['stepCount']} steps · {doc['checkpointCount']} checkpoints · {len(pr)} on every pull request")
