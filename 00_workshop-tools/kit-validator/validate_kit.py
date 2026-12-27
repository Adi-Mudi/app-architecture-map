"""Kit validator for the Architecture Flow workshop (report only, changes nothing; used only in this repository).

  python3 00_workshop-tools/kit-validator/validate_kit.py

Checks the copy-ready tools/workshop-kit/ folder: every *.schema.json is a valid JSON Schema (draft 2020-12), every data file
passes its schema, no JSON object holds the same name twice, and tools/workshop-kit/AGENTS.md stays short, plain and inside tools/workshop-kit/. All findings are shown in one run; exit code 1 on any.
Needs the package jsonschema.
"""
import glob, json, os, re, sys
import jsonschema

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KIT = os.path.join(ROOT, "00_other-repo-tools", sys.argv[1] if len(sys.argv) > 1 else "fullstack", "tools", "workshop-kit")
V = jsonschema.Draft202012Validator
findings = []


def once(pairs):
    names = [k for k, _ in pairs]
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice: raise ValueError(f"name used twice: {', '.join(twice)}")
    return dict(pairs)


def load(path):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f, object_pairs_hook=once)
    except (OSError, ValueError) as e:
        findings.append(f"{os.path.relpath(path, ROOT)}: {e}")


def agents(path):
    if not os.path.exists(path): return findings.append("tools/workshop-kit/AGENTS.md missing")
    t = open(path, encoding="utf-8").read()
    if len(t.splitlines()) > 200 or len(t.encode()) > 16384: findings.append("tools/workshop-kit/AGENTS.md: over 200 lines or 16 KiB")
    if "<!--" in t or re.search(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]", t): findings.append("tools/workshop-kit/AGENTS.md: hidden text")
    if re.search(r"https?:|file:|ftp:|_workshop-|\.\./", t): findings.append("tools/workshop-kit/AGENTS.md: names something outside tools/workshop-kit/")
    for p in re.findall(r"tools/workshop-kit/([A-Za-z0-9_./-]+[A-Za-z0-9_])", t):
        if not os.path.exists(os.path.join(KIT, p)): findings.append(f"tools/workshop-kit/AGENTS.md: missing path tools/workshop-kit/{p}")


def main():
    schemas = sorted(glob.glob(os.path.join(KIT, "**", "*.schema.json"), recursive=True))
    for s in schemas:
        d = load(s)
        try:
            if d is not None: V.check_schema(d)
        except jsonschema.SchemaError as e: findings.append(f"{os.path.relpath(s, ROOT)}: {e.message[:200]}")
    pairs = [(os.path.join(KIT, *p) + ".json", os.path.join(KIT, *p) + ".schema.json")
             for p in (("sequence", "work-order"), ("structure", "structure"), ("drawdb", "engine-types"), ("sequence", "implementation-flow-checklist"))
             if os.path.exists(os.path.join(KIT, *p) + ".json") or p[0] != "drawdb" and p[1] != "implementation-flow-checklist"]
    lists = sorted(glob.glob(os.path.join(KIT, "checklists", "*", "[0-9]*.json")))
    pairs += [(f, os.path.join(os.path.dirname(f), "checklist.schema.json")) for f in lists]
    tpl = sorted(glob.glob(os.path.join(KIT, "templates", "*.template.json")))
    pairs += [(f, os.path.join(KIT, "master-files", os.path.basename(f).replace(".template.", ".schema."))) for f in tpl]
    if not tpl and os.path.isdir(os.path.join(KIT, "templates")): findings.append("kit has no templates")
    if not schemas or not lists: findings.append("kit is empty: no schema or no checklist found")
    for f, s in pairs:
        d, schema = load(f), load(s)
        if d is None or schema is None: continue
        if "outputRule" not in d and not f.endswith(("engine-types.json", ".template.json")): findings.append(f"{os.path.relpath(f, ROOT)}: outputRule missing")
        for e in V(schema, format_checker=V.FORMAT_CHECKER).iter_errors(d):
            findings.append(f"{os.path.relpath(f, ROOT)} {e.json_path}: {e.message[:200]}")
    agents(os.path.join(KIT, "AGENTS.md"))
    for x in sorted(set(findings)): print(x)
    print(f"schemas {len(schemas)} · data files {len(pairs)} · findings {len(set(findings))}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
