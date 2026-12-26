"""Implementation stage flowchart -> tools/workshop-kit/sequence/implementation-flow-checklist.json (+ schema): a complete checklist, no links.
Each checkpoint line of the chart (02_workshop-fullstack/00_flowcharts/06_implementation/01_overview/01_phase-map.html) names its source checkpoint
in data-check; title, pass condition and citation are read from there. data-title / data-condition replace the text where the source
speaks about its own page (Example: "Groups 1-4 ticked"). IDs are step.item; the last group is checked on every pull request.
data-seen is the fingerprint of the source text the rewording was checked against: a later change of the source stops the run.
Stops when a source does not exist, the chart shows another title or ID, a step waits for a later step, or a line needs another page."""
import os, re, json, html, sys, glob, hashlib
WS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "02_workshop-fullstack"))
sys.path.insert(0, os.path.join(WS, "..", "00_workshop-tools"))
from map_version import map_version
from output_rule import OUTPUT_RULE, RULE_SCHEMA, EVIDENCE, MAX_ANSWER
from kit_ref import place
from size_tiers import SCHEMA as TIERS_SCHEMA, checked as tiers_checked
KIT = os.path.join(WS, "..", "00_other-repo-tools", "fullstack", "tools", "workshop-kit")
CHART = "02_workshop-fullstack/00_flowcharts/06_implementation/01_overview/01_phase-map.html"
text = open(os.path.join(WS, "..", CHART), encoding="utf-8").read()
known = {}
for f in sorted(glob.glob(os.path.join(KIT, "checklists", "*", "[0-9]*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for s in d["subtabs"]:
        for lv in s["levels"]:
            for g in lv["groups"]:
                for c in g["checkpoints"]: known[f"checklists/{os.path.basename(os.path.dirname(f))}/" + os.path.basename(f), s["subtab"], c["id"]] = c
norm = lambda x: re.sub(r"\s+", " ", x).replace("’", "'").upper().strip()

LINE = re.compile(r'<g data-check="([^"]+)"(?: data-title="([^"]*)")?(?: data-condition="([^"]*)")?(?: data-seen="([0-9a-f]{12})")?><text[^>]*>(.*?)</text>')

def checks(part, group):
    out = []
    assert part.count("data-check=") == len(LINE.findall(part)), "a checkpoint line of the chart cannot be read"
    for n, (src, title, cond, seen_text, label) in enumerate(LINE.findall(part), 1):
        page, cid = src.split("#"); key = (*place(page), cid)
        assert key in known, f"chart names a checkpoint that does not exist: {src}"
        c = known[key]; now = hashlib.sha256(f"{c['title']}|{c['condition']}".encode()).hexdigest()[:12]
        assert not (title or cond) or seen_text == now, f"{src}: the original text changed or was never checked; compare the reworded line with '{c['title']} — {c['condition']}', then set data-seen=\"{now}\""
        title = html.unescape(title) or c["title"]; shown = norm(html.unescape(label)); want = f"{group}.{n} · "
        assert shown.startswith(want) and norm(title).startswith(shown[len(want):]), f"{src}: chart shows {shown!r}, expected {want}{title}"
        cond = html.unescape(cond) or c["condition"]
        assert not re.search(r"subtab|\btabs?\b|Groups? \d|https?:|Workshop/|_workshop-|may start$", title + " " + cond, re.I), f"{want}not a complete checkpoint on its own: {title} — {cond}"
        out.append({"id": f"{group}.{n}", "title": title, "condition": cond, "citation": c["citation"]})
    assert out, "step without checkpoints"
    return out

A = lambda tag, name: html.unescape(re.search(name + r'="([^"]*)"', tag).group(1))
body, every = re.split(r'(?=<g data-every="pull request")', text)
etag = every[:every.index(">") + 1]
stages = []; seen = []
for chunk in re.split(r'(?=<g data-stage=")', body)[1:]:
    steps = []
    for part in re.split(r'(?=<g data-step=")', chunk)[1:]:
        tag = part[:part.index(">") + 1]; n = int(A(tag, "data-step")); after = [int(x) for x in A(tag, "data-after").split()]
        assert n == len(seen) + 1 and all(a in seen for a in after), f"step {n}: wrong order or waits for a later step"
        seen.append(n)
        steps.append({"step": n, "startsAfter": after, "implement": A(tag, "data-work"), "build": A(tag, "data-build"), "checkpoints": checks(part, n)})
    stages.append({"part": A(chunk[:chunk.index(">") + 1], "data-title"), "stage": A(chunk[:chunk.index(">") + 1], "data-stage"), "cadence": A(chunk[:chunk.index(">") + 1], "data-cadence"), "repeat": A(chunk[:chunk.index(">") + 1], "data-repeat"), "steps": steps})
pr = checks(every, len(seen) + 1)
before = {s["step"]: s["startsAfter"] for g in stages for s in g["steps"]}
need = set(); todo = [len(seen)]
while todo:
    n = todo.pop(); need.add(n); todo += [a for a in before[n] if a not in need]
assert need == set(seen), f"steps no later step waits for, so they could be skipped: {sorted(set(seen) - need)}"
doc = {"$schema": "./implementation-flow-checklist.schema.json", "checklistVersion": map_version(), "outputRule": OUTPUT_RULE,
       "title": "Implementation flow checklist — implement one step, pass its checkpoint, then start the next step",
       "source": "Architecture Map · Implementation flow",
       "rule": "A step starts when every step in startsAfter has passed. A step passes when each of its checkpoints is pass, or n/a with a reason. A fail is fixed inside the same step and checked again. Steps 1 to 6 run once per project, steps 7 to 18 loop once per feature, step 19 runs once per release; group 20 (everyPullRequest) is checked before every merge. Every feature or small item carries a size tier (sizeTiers); all tiers run the same steps, and tier S and M items of one area are children of 1 parent issue.",
       "stepCount": len(seen), "checkpointCount": len(pr) + sum(len(s["checkpoints"]) for g in stages for s in g["steps"]),
       "startAt": "Part A, step 1, checkpoint 1.1",
       "sizeTiers": tiers_checked(KIT),
       "stages": stages,
       "everyPullRequest": {"part": A(etag, "data-title"), "group": len(seen) + 1, "cadence": "Every pull request", "repeat": A(etag, "data-repeat"), "checkpoints": pr}}
order = [c["id"] for g in stages for s in g["steps"] for c in s["checkpoints"]] + [c["id"] for c in pr]
assert order == sorted(order, key=lambda i: [int(x) for x in i.split(".")]) and order[0] == "1.1", "IDs are not in document order"
base = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "checklist.schema.template.json"), encoding="utf-8"))["$defs"]["checkpoint"]
cp = json.loads(json.dumps(base)); del cp["properties"]["where"]; cp["properties"]["evidence"]["pattern"] = EVIDENCE
for k in ("evidence", "reason"): cp["properties"][k]["maxLength"] = MAX_ANSWER
obj = lambda props, opt=(): {"type": "object", "additionalProperties": False, "required": [k for k in props if k not in opt], "properties": props}
T = {"$ref": "#/$defs/text"}; CP = {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/checkpoint"}}
step = obj({"step": {"type": "integer", "minimum": 1}, "startsAfter": {"type": "array", "uniqueItems": True, "items": {"type": "integer", "minimum": 1}}, "implement": T, "build": T, "checkpoints": CP})
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "implementation-flow-checklist.schema.json", "title": "Implementation flow checklist",
          **obj({"$schema": {"type": "string"}, "checklistVersion": {"type": "string", "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"},
                 "outputRule": RULE_SCHEMA,
                 "tailoredFrom": {"description": "Project copies only: the checklistVersion this copy was taken from.", "type": "string", "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"},
                 "feature": {"description": "Project copies only: the feature ID, in the copy made for one feature.", "type": "string", "minLength": 1},
                 "title": T, "source": T, "rule": T, "stepCount": {"type": "integer", "minimum": 1}, "checkpointCount": {"type": "integer", "minimum": 1},
                 "startAt": T, "sizeTiers": TIERS_SCHEMA, "stages": {"type": "array", "minItems": 1, "items": obj({"part": T, "stage": {"enum": ["once", "feature", "release"]}, "cadence": T, "repeat": T,
                 "steps": {"type": "array", "minItems": 1, "items": step}})},
                 "everyPullRequest": obj({"part": T, "group": {"type": "integer", "minimum": 1}, "cadence": T, "repeat": T, "checkpoints": CP})}, ("tailoredFrom", "feature")),
          "$defs": {"text": {"type": "string", "minLength": 1}, "checkpoint": cp}}
for name, data in (("implementation-flow-checklist.json", doc), ("implementation-flow-checklist.schema.json", schema)):
    with open(os.path.join(KIT, "sequence", name), "w", encoding="utf-8") as fh: json.dump(data, fh, indent=2, ensure_ascii=False); fh.write("\n")
print(f"{doc['stepCount']} steps · {doc['checkpointCount']} checkpoints · {len(pr)} on every pull request")
