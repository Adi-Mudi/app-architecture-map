"""Work-order cards ("Where to start") -> JSON.
parse(html) is used by checklist.py and folders.py for each page's "workOrder".
Run as a phase (html_to_json.py workorder) it writes 00_other-repo-tools/fullstack/tools/workshop-kit/sequence/work-order.json:
every work-order card of the map in shell order (map -> phase -> tab), the one place that says where to start.
Card format (reference card on top of an overview or first subtab page): ETVX entry -> task -> verification -> exit."""
import os, re, sys, json, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit_ref import to_kit, FILE, SUBTAB, START
from output_rule import OUTPUT_RULE, RULE_SCHEMA
from size_tiers import SCHEMA as TIERS_SCHEMA, checked as tiers_checked

_INLINE = re.compile(r"</?(?:code|strong|em|b|i|span|a|kbd|sub|sup|mark|small)(?:\s[^>]*)?>", re.I)
def _txt(x): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", _INLINE.sub("", x)))).strip()

CARD = re.compile(r'<div class="card card-accent-green work-order" data-work-order="([a-z]+)"[^>]*>(.*?)</tbody></table>', re.S)
ROW = re.compile(r'<tr data-step="([0-9]+)" data-ref="([^"]*)" data-gate="([^"]*)"><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>', re.S)

def parse(text, page=""):
    out = []
    for m in CARD.finditer(text):
        body = m.group(2)
        before = re.search(r"Before step 1: (.*?)\. A step starts", body, re.S)
        steps = [{"step": int(r[0]), "work": _txt(r[4]), "page": r[1], "exitGate": r[2], "cadence": _txt(r[5]),
                  "startsWhen": _txt(r[6]), "doneWhen": _txt(r[7])} for r in ROW.findall(body)]
        out.append({"scope": m.group(1), "title": _txt(re.search(r"<h4>(.*?)</h4>", body, re.S).group(1)),
                    "page": page, "beforeStep1": _txt(before.group(1)) if before else "",
                    "startHere": page, "steps": steps})  # every card sits on the page where its step 1 starts
    return out

SCHEMA_DEF = {
    "description": "Where to start: the work order of a map, phase or tab (ETVX entry -> task -> verification -> exit; ISO/IEC/IEEE 24774 process description).",
    "type": "array",
    "items": {"type": "object", "additionalProperties": False,
              "required": ["scope", "title", "file", "subtab", "beforeStep1", "startHere", "steps"],
              "properties": {
                  "scope": {"enum": ["map", "phase", "tab"]},
                  "title": {"type": "string", "minLength": 1},
                  "file": FILE, "subtab": SUBTAB,
                  "beforeStep1": {"type": "string", "minLength": 1},
                  "startHere": START,
                  "steps": {"type": "array", "minItems": 1, "items": {
                      "type": "object", "additionalProperties": False,
                      "required": ["step", "work", "file", "subtab", "exitGate", "cadence", "startsWhen", "doneWhen"],
                      "properties": {
                          "step": {"type": "integer", "minimum": 1},
                          "work": {"type": "string", "minLength": 1},
                          "file": FILE, "subtab": SUBTAB,
                          "exitGate": {"description": "Checkpoint ID of the exit gate; empty when the page has no numbered gate yet.", "type": "string", "pattern": "^([0-9]+\\.[0-9]+)?$"},
                          "cadence": {"type": "string", "minLength": 1},
                          "startsWhen": {"type": "string", "minLength": 1},
                          "doneWhen": {"type": "string", "minLength": 1}}}}}}}

def no_links(x):
    """The same schema for cards inside a checklist: without file, subtab and startHere."""
    L = ("file", "subtab", "startHere")
    if isinstance(x, list): return [no_links(v) for v in x if v not in L]
    return {k: no_links(v) for k, v in x.items() if k not in L} if isinstance(x, dict) else x
SCHEMA_NO_LINKS = no_links(SCHEMA_DEF)

if __name__ == "__main__":
    WS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "02_workshop-fullstack"))
    ROOT = os.path.dirname(WS)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pages"))
    from pages import html_of, menu, tab_pages
    KIND = globals().get("KIND", "fullstack")
    m = menu(KIND)
    pages = [p["path"] for p in m["primary"]]
    for p in m["primary"]:
        for t in m["tabs"][p["id"]]: pages += [x for x, _ in tab_pages(t)]
    seen = []; cards = []
    for p in pages:
        if p in seen: continue
        seen.append(p)
        cards += parse(html_of(p), p)
    order = {"map": 0, "phase": 1, "tab": 2}
    cards.sort(key=lambda c: order[c["scope"]])  # stable: shell order inside each scope
    for c in cards:
        for s in c["steps"]:
            if s["page"]: assert os.path.exists(os.path.join(ROOT, s["page"])), s["page"]
    kit = os.path.join(WS, "..", "00_other-repo-tools", KIND, "tools", "workshop-kit", "sequence"); os.makedirs(kit, exist_ok=True)
    doc = {"$schema": "./work-order.schema.json", "title": "Where to start — work order of the Architecture Map",
           "source": "Architecture Map · work order", "outputRule": OUTPUT_RULE,
           "startHere": cards[0]["startHere"] if cards else "", "cardCount": len(cards),
           "stepCount": sum(len(c["steps"]) for c in cards), "sizeTiers": tiers_checked(os.path.join(WS, "..", "00_other-repo-tools", "fullstack", "tools", "workshop-kit")) if KIND == "fullstack" else None, "cards": cards}
    if KIND != "fullstack": del doc["sizeTiers"]
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "work-order.schema.json",
              "title": "Work order of the Architecture Map", "type": "object", "additionalProperties": False,
              "required": [k for k in ["$schema", "title", "source", "outputRule", "startHere", "cardCount", "stepCount", "sizeTiers", "cards"] if KIND == "fullstack" or k != "sizeTiers"],
              "properties": {"$schema": {"type": "string"}, "title": {"type": "string"}, "source": {"type": "string"}, "outputRule": RULE_SCHEMA,
                             "startHere": START, "cardCount": {"type": "integer"}, "stepCount": {"type": "integer"}, "sizeTiers": TIERS_SCHEMA,
                             "cards": SCHEMA_DEF}}
    with open(os.path.join(kit, "work-order.json"), "w", encoding="utf-8") as fh: json.dump(to_kit(doc, links=True), fh, indent=2, ensure_ascii=False); fh.write("\n")
    with open(os.path.join(kit, "work-order.schema.json"), "w", encoding="utf-8") as fh: json.dump(schema, fh, indent=2, ensure_ascii=False); fh.write("\n")
    print(f"{len(cards)} cards · {doc['stepCount']} steps · {sum(1 for c in cards if c['scope']=='map')} map · "
          f"{sum(1 for c in cards if c['scope']=='phase')} phase · {sum(1 for c in cards if c['scope']=='tab')} tab")
