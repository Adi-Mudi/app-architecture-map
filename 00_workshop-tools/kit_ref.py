"""The kit is copied into other projects as one tools/workshop-kit/ folder, so no kit file may name a page of this repository.
Checklists hold checkpoints only: no links. sequence/work-order.json alone names the checklist file and subtab of each step, inside tools/workshop-kit/."""
import re
def place(page):
    """02_workshop-fullstack/06_implementation/02_stack/05_stack-lock.json -> ("checklists/06_implementation/02_stack.json", "05_stack-lock")"""
    if not page: return "", ""
    m = re.fullmatch(r"0\d_workshop-[a-z]+/(\d+_([a-z-]+))/([^/]+)/(.+)\.json", page)
    assert m, f"not a map page: {page}"
    folder, phase, tab, sub = m.groups()
    return ("structure/structure.json", tab) if phase == "folders" else (f"checklists/{folder}/{tab}.json", sub)
def to_kit(x, links=False):
    """page -> "subtab" on a checklist entry that holds levels; on every other entry dropped, or file + subtab when links is True."""
    if isinstance(x, list): return [to_kit(v, links) for v in x]
    if not isinstance(x, dict): return x
    out = {}
    for k, v in x.items():
        if k == "page":
            f, s = place(v)
            if "levels" in x: out["subtab"] = s
            elif links: out["file"], out["subtab"] = f, s
        elif k == "startHere":
            if links: out[k] = "#".join(place(v))
        else: out[k] = to_kit(v, links)
    return out
FILE = {"description": "File inside this tools/workshop-kit/ folder.", "type": "string", "pattern": r"^(checklists/[0-9]{2}_[a-z-]+/[0-9]{2}_[a-z-]+|structure/structure)\.json$"}
SUBTAB = {"description": "Name of one part of a checklist file.", "type": "string", "pattern": "^[0-9]{2}_[a-z0-9-]+(/[0-9]{2}_[a-z0-9-]+)?$"}
START = {"description": "file#subtab inside this tools/workshop-kit/ folder.", "type": "string", "pattern": r"^[a-z]+/.+\.json#[0-9]{2}_.+$"}
