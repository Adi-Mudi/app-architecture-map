#!/usr/bin/env python3
"""Level content check for DrawDB exports (Conceptual 3.16 · Logical 2.20 · Physical 1.22).

  check_levels.py conceptual design/db/erd/conceptual.json [--glossary g.json]
  check_levels.py logical    design/db/erd/logical.json  --against design/db/erd/conceptual.json [--glossary g.json]
  check_levels.py physical   design/db/erd/physical.json --against design/db/erd/logical.json [--technical created_at,updated_at] [--glossary g.json]
  check_levels.py --self-test

Step 1 validates the file against <level>.schema.json (any JSON Schema 2020-12 validator can run the schemas on their own).
Step 2 runs the checks a schema cannot express: fields vs lines, business keys, foreign-key indexes, types per domain
for the engine in the file (engine-types.json), cross-level match and glossary terms.
Every finding carries the B mark of the map's bad example. Exit 0 = 0 errors, 1 = errors, 2 = cannot run.
Engine-neutral: works for every DrawDB engine; the engine is read from the file, never assumed."""
import sys, os, json, re, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
LEVELS = ("conceptual", "logical", "physical")

def load(p):
    with open(p, encoding="utf-8") as fh: return json.load(fh)

def schema_findings(level, doc):
    try:
        import jsonschema
    except ImportError:
        print("check_levels: the Python package jsonschema is needed (pip install jsonschema), or run the schema with any JSON Schema 2020-12 validator", file=sys.stderr)
        sys.exit(2)
    schema = load(os.path.join(HERE, f"{level}.schema.json"))
    out = []
    for e in jsonschema.Draft202012Validator(schema).iter_errors(doc):
        node, mark, cp = schema, "DRAWDB", ""
        for k in e.absolute_schema_path:
            try: node = node[k]
            except (KeyError, IndexError, TypeError): break
            if isinstance(node, dict) and "x-mark" in node:
                mark, cp, desc = node["x-mark"], node.get("x-checkpoint", ""), node.get("description", "")
        where = "/".join(str(p) for p in e.absolute_path)
        out.append((mark, where, f"{e.message[:140]}" + (f" — {cp}" if cp else "")))
    return out

def link_sides(doc):
    """(link field ids per table, identity field ids per table) — the many side holds the link field."""
    link, target = {}, {}
    for r in doc.get("relationships", []):
        if r["cardinality"] == "one_to_many": child, cf, parent, pf = r["endTableId"], r["endFieldId"], r["startTableId"], r["startFieldId"]
        else: child, cf, parent, pf = r["startTableId"], r["startFieldId"], r["endTableId"], r["endFieldId"]
        link.setdefault(child, set()).add(cf); target.setdefault(parent, set()).add(pf)
    return link, target

def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def glossary_words(path):
    g = load(path)
    words = {w for t in g.get("terms", []) for w in re.split(r"[\s_\-]+", t.lower()) if w}
    return words | {a.lower() for a in g.get("abbreviations", {})}, {norm(t) for t in g.get("terms", [])}

def deep_checks(level, doc, against=None, glossary=None, technical=()):
    out = []
    tables = doc.get("tables", []); byid = {t["id"]: t for t in tables}
    link, target = link_sides(doc)
    if level == "conceptual":
        for t in tables:
            links = link.get(t["id"], set())
            ident = [f for f in t["fields"] if f["id"] not in links]
            if not ident and len(links) >= 2: out.append(("B11", t["name"], "box holds only link fields: a junction box — keep many-to-many as a list row and a note (Conceptual 7.11)"))
            elif len(ident) != 1: out.append(("B3", t["name"], f"{len(ident)} fields that are not link fields; exactly 1 identity field allowed (Conceptual 3.8 · 7.3)"))
        if glossary:
            _, terms = glossary
            for t in tables:
                if norm(t["name"]) not in terms: out.append(("GLOSSARY", t["name"], "box name is not a glossary term (Conceptual 4.19)"))
    if level in ("logical", "physical"):
        for t in tables:
            kind = t.get("comment", "").split(":", 1)[0]
            pk = [f for f in t["fields"] if f.get("primary")]
            if level == "logical" and kind != "junction" and pk:
                if not any(f.get("unique") and not f.get("primary") for f in t["fields"]) and not t.get("uniqueConstraints"):
                    out.append(("B6", t["name"], "only the primary key is unique: business key not UNIQUE (Logical 8.6)"))
            for f in t["fields"]:
                if f["name"].endswith("_id") and not f.get("primary") and f["id"] not in link.get(t["id"], set()):
                    out.append(("B7", f"{t['name']}.{f['name']}", "foreign-key-named field with no relationship line (Logical 8.7)"))
        if glossary:
            words, _ = glossary
            mark = "B13" if level == "logical" else "GLOSSARY"
            for t in tables:
                for name in [t["name"]] + [f["name"] for f in t["fields"]]:
                    bad = [w for w in name.split("_") if w and w not in words]
                    if bad: out.append((mark, f"{t['name']}.{name}" if name != t["name"] else name, f"words outside the glossary and abbreviation list: {', '.join(bad)} (ISO/IEC 11179-5)"))
    if level == "physical":
        et = load(os.path.join(HERE, "engine-types.json"))
        eng = doc.get("database")
        per = et["engines"].get(eng, {}).get("typesPerDomain", {})
        keytypes = set()
        for t in tables:
            pkf = [f for f in t["fields"] if f.get("primary")]
            if t.get("comment", "").split(":", 1)[0] != "junction":
                keytypes |= {f["type"] for f in pkf if f["type"] and f.get("comment", "").startswith("domain: identifier")}
            idx_first = {i["fields"][0] for i in t.get("indices", []) if i.get("fields")}
            first_pk = pkf[0]["name"] if pkf else None
            for f in t["fields"]:
                if f["id"] in link.get(t["id"], set()) and f["name"] not in idx_first and f["name"] != first_pk:
                    out.append(("B6", f"{t['name']}.{f['name']}", "foreign key without an index (Physical 7.6)"))
                m = re.match(r"domain: (\w+)", f.get("comment", ""))
                if m and per and f["type"] and f["type"] not in per.get(m.group(1), []):
                    d = m.group(1)
                    mk = {"amount": "B2", "decimal": "B2", "instant": "B4", "date": "B12"}.get(d, "TYPE")
                    out.append((mk, f"{t['name']}.{f['name']}", f"{f['type']} is not a {eng} type for domain {d}; allowed: {', '.join(per.get(d, []))} (engine-types.json)"))
        if len(keytypes) > 1: out.append(("B5", "primary keys", f"mixed key types: {', '.join(sorted(keytypes))} (Physical 7.5)"))
        for r in doc.get("relationships", []):
            child = byid.get(r["endTableId"] if r["cardinality"] == "one_to_many" else r["startTableId"], {})
            if r["deleteConstraint"] == "Cascade" and child.get("comment", "").startswith("history:"):
                out.append(("B10", r.get("name") or r["id"], f"cascade delete into history table {child.get('name')} (Physical 7.10)"))
    if against:
        other = load(against)
        if level == "logical":
            boxes = {t["name"] for t in other.get("tables", [])}
            used = set()
            for t in tables:
                kind, _, rest = t.get("comment", "").partition(":")
                rest = rest.strip()
                if kind in ("entity", "subtype", "history"):
                    if rest not in boxes: out.append(("B15", t["name"], f"{kind}: {rest} is not a Conceptual box (Logical 8.15)"))
                    used.add(rest)
            for b in sorted(boxes - used): out.append(("COVER", b, "Conceptual box with no Logical table (Logical 7.2)"))
        if level == "physical":
            lt = {t["name"]: {f["name"]: f for f in t["fields"]} for t in other.get("tables", [])}
            for t in tables:
                if t["name"] not in lt:
                    out.append(("B11", t["name"], "table not in Logical (Physical 7.11)")); continue
                for f in t["fields"]:
                    lf = lt[t["name"]].get(f["name"])
                    if lf is None:
                        if f["name"] not in technical: out.append(("B11", f"{t['name']}.{f['name']}", "column not in Logical and not a named technical column (Physical 7.11)"))
                    elif bool(lf.get("notNull")) and not f.get("notNull"):
                        out.append(("B9", f"{t['name']}.{f['name']}", "required in Logical, nullable here (Physical 7.9)"))
                    elif lf.get("comment", "").split()[:2] != f.get("comment", "").split()[:2]:
                        out.append(("FMT", f"{t['name']}.{f['name']}", "domain differs from Logical (Physical 6.8)"))
            for name in sorted(set(lt) - {t["name"] for t in tables}): out.append(("COVER", name, "Logical table missing in Physical (Physical 6.8)"))
    return out

def run(level, path, against=None, glossary=None, technical=(), quiet=False):
    doc = load(path)
    g = glossary_words(glossary) if glossary else None
    found = schema_findings(level, doc) + deep_checks(level, doc, against, g, technical)
    if not quiet:
        for mark, where, msg in found: print(f"  {mark:8} {where}: {msg}")
        print(f"{level} · {os.path.basename(path)} · errors {len(found)}")
    return found

def self_test():
    ex = os.path.join(HERE, "examples"); exp = load(os.path.join(ex, "expected.json"))["marks"]; gl = os.path.join(ex, "glossary.json")
    et = load(os.path.join(HERE, "engine-types.json")); fails = 0
    cases = [("conceptual", "conceptual.good.json", None), ("logical", "logical.good.json", "conceptual.good.json")]
    cases += [("physical", f"physical.good.{e}.json", "logical.good.json") for e in et["engines"]]
    for level, f, ag in cases:
        found = run(level, os.path.join(ex, f), os.path.join(ex, ag) if ag else None, gl, quiet=True)
        ok = not found; fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'} {f}: {len(found)} errors (want 0)")
        if not ok:
            for x in found[:8]: print("       ", x)
    for level, f, ag in [("conceptual", "conceptual.bad.json", None), ("logical", "logical.bad.json", "conceptual.good.json"),
                         ("physical", "physical.bad.json", "physical.bad.logical.json")]:
        found = run(level, os.path.join(ex, f), os.path.join(ex, ag) if ag else None, gl, quiet=True)
        got = sorted({m for m, _, _ in found if re.match(r"^B[0-9]+$", m)}, key=lambda x: int(x[1:]))
        want = exp[f]; ok = got == want; fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'} {f}: marks {' '.join(got)}" + ("" if ok else f" (want {' '.join(want)}; missing {sorted(set(want)-set(got))}, extra {sorted(set(got)-set(want))})"))
    print(f"self-test · {len(cases) + 3} files · failures {fails}")
    return fails

if __name__ == "__main__":
    if "--self-test" in sys.argv: sys.exit(1 if self_test() else 0)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("level", choices=LEVELS); ap.add_argument("file")
    ap.add_argument("--against", help="the level above: conceptual file for logical, logical file for physical")
    ap.add_argument("--glossary", help='JSON: {"terms": [...], "abbreviations": {...}}')
    ap.add_argument("--technical", default="", help="comma list of technical columns allowed in Physical only")
    a = ap.parse_args()
    found = run(a.level, a.file, a.against, a.glossary, tuple(x for x in a.technical.split(",") if x))
    sys.exit(1 if found else 0)
