#!/usr/bin/env python3
"""Level content check for DrawDB exports (Conceptual 7.16 · Logical 6.19 · Physical 2.21).

  check_levels.py conceptual design/db/erd/conceptual.json [--glossary g.json]
  check_levels.py logical    design/db/erd/logical.json  --against design/db/erd/conceptual.json [--glossary g.json]
  check_levels.py physical   design/db/erd/physical.json --against design/db/erd/logical.json [--technical created_at,updated_at] [--glossary g.json]
  add --pass outline for pass 1 (conceptual outline · logical key-based · physical transformation)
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

def deep_checks(level, doc, against=None, glossary=None, technical=(), pass_="full"):
    out = []
    tables = doc.get("tables", []); byid = {t["id"]: t for t in tables}
    link, target = link_sides(doc)
    if level == "conceptual":
        for t in tables:
            links = link.get(t["id"], set())
            ident = [f for f in t["fields"] if f["id"] not in links]
            if not ident and len(links) >= 2: out.append(("B11", t["name"], "box holds only link fields: a junction box — keep many-to-many as a list row and a note (Conceptual 10.11)"))
            elif len(ident) != 1: out.append(("B3", t["name"], f"{len(ident)} fields that are not link fields; exactly 1 identity field allowed (Conceptual 7.8 · 10.3)"))
        if glossary:
            _, terms = glossary
            for t in tables:
                if norm(t["name"]) not in terms: out.append(("GLOSSARY", t["name"], "box name is not a glossary term (Conceptual 8.19)"))
    if level in ("logical", "physical"):
        for t in tables:
            kind = t.get("comment", "").split(":", 1)[0]
            pk = [f for f in t["fields"] if f.get("primary")]
            single = kind == "singleton" or (kind == "system" and any(f.get("check") for f in pk) and len(pk) == 1)
            if level == "logical" and single:
                if not any(f.get("check") for f in pk):
                    out.append(("B6", t["name"], "singleton table without a check rule fixing its 1 key value (Logical 5.2)"))  # system: single-row tables take this path too
            elif level == "logical" and kind != "junction" and pk:
                if not any(f.get("unique") and not f.get("primary") for f in t["fields"]) and not t.get("uniqueConstraints"):
                    out.append(("B6", t["name"], "only the primary key is unique: business key not UNIQUE (Logical 13.6)"))
            if level == "logical" and pass_ == "outline":
                keyish = {x for u in (t.get("uniqueConstraints") or []) for x in u.get("fields", [])}
                for f in t["fields"]:
                    if not (f.get("primary") or f.get("unique") or f["name"] in keyish or f["id"] in link.get(t["id"], set())):
                        out.append(("PASS", f"{t['name']}.{f['name']}", "non-key column in the key-based pass; it belongs to pass 2 (Logical 5.1)"))
            if level == "physical" and pass_ == "outline":
                for i in t.get("indices", []):
                    if i.get("name", "").startswith("ix_"):
                        out.append(("PASS", f"{t['name']}.{i['name']}", "tuning index in the transformation pass; it belongs to pass 2 (Physical 4.1)"))
            for f in t["fields"]:
                if f["name"].endswith("_id") and not f.get("primary") and f["id"] not in link.get(t["id"], set()):
                    out.append(("B7", f"{t['name']}.{f['name']}", "foreign-key-named field with no relationship line (Logical 13.7)"))
        if glossary:
            words, _ = glossary
            mark = "B13" if level == "logical" else "GLOSSARY"
            for t in tables:
                for name in [t["name"]] + [f["name"] for f in t["fields"]]:
                    bad = [w for w in name.split("_") if w and w not in words]
                    if bad: out.append((mark, f"{t['name']}.{name}" if name != t["name"] else name, f"words outside the glossary and abbreviation list: {', '.join(bad)} (ISO/IEC 11179-5)"))
    if level == "logical":
        areas = doc.get("subjectAreas", [])
        def area_of(t):
            for a in areas:
                if a.get("x", 0) <= t.get("x", 0) < a.get("x", 0) + a.get("width", 0) and a.get("y", 0) <= t.get("y", 0) < a.get("y", 0) + a.get("height", 0):
                    return a.get("name", "")
            return ""
        for t in tables:
            is_sys = t.get("comment", "").startswith("system:")
            in_sys = re.search(r"\bsystem\b", area_of(t), re.I) is not None
            if is_sys and not in_sys: out.append(("B16", t["name"], "system: table outside the System subject area (Logical 2.16 · 13.16)"))
            if in_sys and not is_sys: out.append(("B16", t["name"], "table in the System subject area without a system: comment (Logical 2.16 · 13.16)"))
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
                if pass_ == "full" and f["id"] in link.get(t["id"], set()) and f["name"] not in idx_first and f["name"] != first_pk:
                    out.append(("B6", f"{t['name']}.{f['name']}", "foreign key without an index (Physical 10.6)"))
                m = re.match(r"domain: (\w+)", f.get("comment", ""))
                if m and per and f["type"] and f["type"] not in per.get(m.group(1), []):
                    d = m.group(1)
                    mk = {"amount": "B2", "decimal": "B2", "instant": "B4", "date": "B12"}.get(d, "TYPE")
                    out.append((mk, f"{t['name']}.{f['name']}", f"{f['type']} is not a {eng} type for domain {d}; allowed: {', '.join(per.get(d, []))} (engine-types.json)"))
        if len(keytypes) > 1: out.append(("B5", "primary keys", f"mixed key types: {', '.join(sorted(keytypes))} (Physical 10.5)"))
        for r in doc.get("relationships", []):
            child = byid.get(r["endTableId"] if r["cardinality"] == "one_to_many" else r["startTableId"], {})
            if r["deleteConstraint"] == "Cascade" and child.get("comment", "").startswith("history:"):
                out.append(("B10", r.get("name") or r["id"], f"cascade delete into history table {child.get('name')} (Physical 10.10)"))
    if against:
        other = load(against)
        if level == "logical":
            boxes = {t["name"] for t in other.get("tables", [])}
            used = set()
            for t in tables:
                kind, _, rest = t.get("comment", "").partition(":")
                rest = rest.strip()
                # system: tables trace to a requirement or ADR, never to a Conceptual box (Logical 2.16 · 12.2)
                if kind in ("entity", "subtype", "history", "reference", "singleton"):
                    if rest not in boxes: out.append(("B15", t["name"], f"{kind}: {rest} is not a Conceptual box (Logical 13.15)"))
                    used.add(rest)
            for b in sorted(boxes - used): out.append(("COVER", b, "Conceptual box with no Logical table (Logical 12.2)"))
        if level == "physical":
            lt = {t["name"]: {f["name"]: f for f in t["fields"]} for t in other.get("tables", [])}
            for t in tables:
                if t["name"] not in lt:
                    out.append(("B11", t["name"], "table not in Logical (Physical 10.11)")); continue
                for f in t["fields"]:
                    lf = lt[t["name"]].get(f["name"])
                    if lf is None:
                        if f["name"] not in technical: out.append(("B11", f"{t['name']}.{f['name']}", "column not in Logical and not a named technical column (Physical 10.11)"))
                    elif bool(lf.get("notNull")) and not f.get("notNull"):
                        out.append(("B9", f"{t['name']}.{f['name']}", "required in Logical, nullable here (Physical 10.9)"))
                    elif lf.get("comment", "").split()[:2] != f.get("comment", "").split()[:2]:
                        out.append(("FMT", f"{t['name']}.{f['name']}", "domain differs from Logical (Physical 9.8)"))
            for name in sorted(set(lt) - {t["name"] for t in tables}): out.append(("COVER", name, "Logical table missing in Physical (Physical 9.8)"))
    return out

def run(level, path, against=None, glossary=None, technical=(), quiet=False, pass_="full"):
    doc = load(path)
    g = glossary_words(glossary) if glossary else None
    found = schema_findings(level, doc) + deep_checks(level, doc, against, g, technical, pass_)
    if not quiet:
        for mark, where, msg in found: print(f"  {mark:8} {where}: {msg}")
        print(f"{level} ({pass_} pass) · {os.path.basename(path)} · errors {len(found)}")
    return found

def self_test():
    ex = os.path.join(HERE, "examples"); exp = load(os.path.join(ex, "expected.json"))["marks"]; gl = os.path.join(ex, "glossary.json")
    et = load(os.path.join(HERE, "engine-types.json")); fails = 0
    cases = [("conceptual", "conceptual.good.json", None), ("logical", "logical.good.json", "conceptual.good.json")]
    cases += [("physical", f"physical.good.{e}.json", "logical.good.json") for e in et["engines"]]
    cases = [c + ("full",) for c in cases]
    cases += [("conceptual", "conceptual.good.json", None, "outline"), ("logical", "logical.outline.json", "conceptual.good.json", "outline")]
    cases += [("physical", f"physical.outline.{e}.json", "logical.good.json", "outline") for e in et["engines"]]
    for level, f, ag, ps in cases:
        found = run(level, os.path.join(ex, f), os.path.join(ex, ag) if ag else None, gl, quiet=True, pass_=ps)
        ok = not found; fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'} {f} ({ps}): {len(found)} errors (want 0)")
        if not ok:
            for x in found[:8]: print("       ", x)
    for level, f, ag in [("conceptual", "conceptual.bad.json", None), ("logical", "logical.bad.json", "conceptual.good.json"),
                         ("physical", "physical.bad.json", "physical.bad.logical.json")]:
        found = run(level, os.path.join(ex, f), os.path.join(ex, ag) if ag else None, gl, quiet=True)
        got = sorted({m for m, _, _ in found if re.match(r"^B[0-9]+$", m)}, key=lambda x: int(x[1:]))
        want = exp[f]; ok = got == want; fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'} {f}: marks {' '.join(got)}" + ("" if ok else f" (want {' '.join(want)}; missing {sorted(set(want)-set(got))}, extra {sorted(set(got)-set(want))})"))
    late = [("logical", "logical.good.json", "conceptual.good.json")] + [("physical", f"physical.good.{e}.json", "logical.good.json") for e in et["engines"]]
    for level, f, ag in late:
        found = run(level, os.path.join(ex, f), os.path.join(ex, ag), gl, quiet=True, pass_="outline")
        ok = any(m == "PASS" for m, _, _ in found); fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'} {f} (outline): pass-2 content caught = {sum(m == 'PASS' for m, _, _ in found)}")
    print(f"self-test · {len(cases) + 3 + len(late)} runs · failures {fails}")
    return fails

if __name__ == "__main__":
    if "--self-test" in sys.argv: sys.exit(1 if self_test() else 0)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("level", choices=LEVELS); ap.add_argument("file")
    ap.add_argument("--against", help="the level above: conceptual file for logical, logical file for physical")
    ap.add_argument("--glossary", help='JSON: {"terms": [...], "abbreviations": {...}}')
    ap.add_argument("--pass", dest="pass_", choices=("outline", "full"), default="full",
                    help="outline = pass 1 (conceptual outline · logical key-based · physical transformation); full = pass 2")
    ap.add_argument("--technical", default="", help="comma list of technical columns allowed in Physical only")
    a = ap.parse_args()
    found = run(a.level, a.file, a.against, a.glossary, tuple(x for x in a.technical.split(",") if x), pass_=a.pass_)
    sys.exit(1 if found else 0)
