#!/usr/bin/env python3
"""Updates the tools/ folder of a project that already has one, from this newer kit.

  python3 <new kit>/tools/update_kit.py <project>/tools            shows every change, writes nothing
  python3 <new kit>/tools/update_kit.py <project>/tools --apply    makes the changes
  ... --replace drawdb/check_levels.py                              takes the kit version of a file that was kept (repeatable)

Rules:
- Checklists: new text and new checkpoints come in; status, evidence, reason, checkedOn and checkedBy stay with
  their checkpoint. Checkpoints are found by page + title, never by ID, because IDs move when checkpoints are added.
- A result whose pass condition changed goes back to "open"; its evidence stays and the reason names the old status.
- Results and own checkpoints that have no place in the new kit are saved in tools/update-report-<version>.json.
- Other kit files are replaced only when the project's kit-manifest.json proves nobody edited them. Otherwise the
  project file is kept and listed.
- Files that only the project has are never touched. Nothing is ever deleted.
Needs Python 3.9+. With the jsonschema package installed, each merged checklist is validated before anything is written.
"""
import argparse, hashlib, json, os, sys, tempfile

KIT = os.path.dirname(os.path.abspath(__file__))
MANIFEST = "kit-manifest.json"
RESULT = ("status", "evidence", "reason", "checkedOn", "checkedBy")


def sha(path):
    with open(path, "rb") as fh: return hashlib.sha256(fh.read()).hexdigest()


def load(path):
    with open(path, encoding="utf-8") as fh: return json.load(fh)


def dump(doc): return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def vkey(v): return tuple(int(x) for x in v.split("+")[0].split("-")[0].split("."))


def is_checklist(rel):
    p = rel.split("/")
    return len(p) == 3 and p[0] == "checklists" and p[2][:1].isdigit() and p[2].endswith(".json")


def points(doc):
    for s in doc["subtabs"]:
        for lv in s["levels"]:
            for g in lv["groups"]:
                for c in g["checkpoints"]: yield s["page"], c


def filled(c):
    """True when somebody recorded a result; a bare "open" is not a result."""
    return any(c.get(k) for k in RESULT if k != "status") or c.get("status", "open") != "open"


def norm(t): return " ".join(t.split()).casefold()


def merge(old, new, version):
    """Returns (merged checklist, facts). `new` is changed in place."""
    left = [[p, c, False] for p, c in points(old)]   # page, checkpoint, used
    tracked = any(any(k in c for k in RESULT) for _, c, _ in left)
    facts = {"added": 0, "kept": 0, "reopened": [], "reworded": 0, "unplaced": []}
    targets = list(points(new))
    match = {}
    # strict to loose; a looser rule is used only when exactly one old and one new checkpoint fit it
    rules = [lambda p, c: (p, norm(c["title"]), norm(c["condition"])),
             lambda p, c: (p, norm(c["title"])),
             lambda p, c: (norm(c["title"]), norm(c["condition"])),
             lambda p, c: (p, norm(c["condition"]))]
    for rule in rules:
        olds, news = {}, {}
        for i, (p, c, used) in enumerate(left):
            if not used: olds.setdefault(rule(p, c), []).append(i)
        for j, (p, c) in enumerate(targets):
            if j not in match: news.setdefault(rule(p, c), []).append(j)
        for key, js in news.items():
            if len(js) == 1 and len(olds.get(key, [])) == 1:
                match[js[0]] = olds[key][0]; left[olds[key][0]][2] = True
    for j, (_, c) in enumerate(targets):
        if j not in match:
            facts["added"] += 1
            if tracked: c["status"] = "open"
            continue
        o = left[match[j]][1]
        for k in RESULT:
            if k in o: c[k] = o[k]
        changed = norm(o["condition"]) != norm(c["condition"])
        facts["reworded"] += changed
        if filled(o):
            facts["kept"] += 1
            if changed and o.get("status") in ("pass", "fail", "n/a"):
                c["status"] = "open"
                c["reason"] = f"Pass condition changed in kit {version}; was {o['status']}" + (f": {o['reason']}" if o.get("reason") else "")
                facts["reopened"].append(f"{c['id']} {c['title']}")
    facts["unplaced"] = [{"page": p, **c} for p, c, used in left if not used]
    new["tailoredFrom"] = version
    return new, facts


def validator(target, rel):
    """Schema that will sit beside the checklist after the update; None without the jsonschema package."""
    try: from jsonschema import Draft202012Validator
    except ImportError: return None
    d = os.path.dirname(rel)
    return lambda schema_bytes: Draft202012Validator(json.loads(schema_bytes)), d + "/checklist.schema.json"


def write(path, data):
    path = os.path.realpath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "wb") as fh: fh.write(data)
        os.chmod(tmp, mode); os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp): os.unlink(tmp)
        raise


def main(argv=None):
    ap = argparse.ArgumentParser(description="Updates a project's tools/ folder from this newer kit.")
    ap.add_argument("target", help="the project's tools/ folder")
    ap.add_argument("--apply", action="store_true", help="write the changes (without it nothing is written)")
    ap.add_argument("--replace", action="append", default=[], metavar="FILE", help="take the kit version of this kept file")
    a = ap.parse_args(argv)
    tgt = os.path.abspath(a.target)
    manifest = load(os.path.join(KIT, MANIFEST)); version = manifest["kitVersion"]
    if os.path.realpath(tgt) == os.path.realpath(KIT): sys.exit("stop: the target is this kit itself; name the project's tools/ folder")
    if not os.path.isdir(os.path.join(tgt, "checklists")):
        sys.exit(f"stop: {tgt} holds no kit (no checklists/ folder). For a new project, copy this tools/ folder into its root.")
    broken = [r for r, h in manifest["files"].items() if not os.path.isfile(os.path.join(KIT, r)) or sha(os.path.join(KIT, r)) != h]
    if broken: sys.exit("stop: this kit was changed after it was built, use a fresh copy: " + ", ".join(broken[:5]))
    unknown = [r for r in a.replace if r not in manifest["files"] or is_checklist(r)]
    if unknown: sys.exit("stop: --replace takes kit files other than checklists: " + ", ".join(unknown))
    mpath = os.path.join(tgt, MANIFEST)
    before = load(mpath) if os.path.exists(mpath) else {"kitVersion": None, "files": {}}
    if before["kitVersion"] and vkey(before["kitVersion"]) > vkey(version):
        sys.exit(f"stop: the project holds kit {before['kitVersion']}, newer than this one ({version})")

    out, new, replaced, kept, rows, report = {}, [], [], [], [], {}
    for rel, digest in manifest["files"].items():
        src, dst = os.path.join(KIT, rel), os.path.join(tgt, rel)
        with open(src, "rb") as fh: data = fh.read()
        if not os.path.exists(dst):
            out[rel] = dump({**json.loads(data), "tailoredFrom": version}) if is_checklist(rel) else data
            new.append(rel); continue
        if is_checklist(rel):
            doc, f = merge(load(dst), json.loads(data), version)
            rows.append((rel, f))
            if f["unplaced"]: report[rel] = f["unplaced"]
            b = dump(doc)
            if b != open(dst, "rb").read(): out[rel] = b
            continue
        have = sha(dst)
        if have == digest: continue
        if rel in a.replace or before["files"].get(rel) == have: out[rel] = data; replaced.append(rel)
        else: kept.append(rel)

    bad, checked = [], True
    for rel, _ in rows:
        v = validator(tgt, rel)
        if v is None: checked = False; break
        make, srel = v
        schema = out.get(srel) or open(os.path.join(tgt, srel), "rb").read()
        doc = json.loads(out[rel]) if rel in out else load(os.path.join(tgt, rel))
        for e in list(make(schema).iter_errors(doc))[:1]: bad.append(f"{rel}: {e.json_path} {e.message[:120]}")

    tot = lambda k: sum(len(f[k]) if isinstance(f[k], list) else f[k] for _, f in rows)
    print(f"kit {before['kitVersion'] or 'without a manifest'} -> {version} · {tgt}\n")
    for rel, f in rows:
        n = {"new": f["added"], "reworded": f["reworded"], "results kept": f["kept"], "reopened": len(f["reopened"]), "only in the project": len(f["unplaced"])}
        if any(n.values()): print(f"  {rel}: " + " · ".join(f"{v} {k}" for k, v in n.items() if v))
        for x in f["reopened"]: print(f"      reopened {x}")
    print(f"\nchecklists: {tot('added')} new checkpoints · {tot('reworded')} reworded · {tot('kept')} results kept · {tot('reopened')} of them reopened · {tot('unplaced')} only in the project")
    for label, xs in (("new files", new), ("replaced (not edited in the project)", replaced), ("KEPT: edited in the project or cannot be proven unedited", kept)):
        if xs: print(f"{label}: {len(xs)}"); [print("  " + x) for x in xs]
    if kept: print("  compare them by hand, then take the kit version with --replace <file> where you want it")
    if not checked: print("note: the jsonschema package is missing, so the merged checklists were not validated")
    if bad:
        print("\nstop: merged checklists do not fit their schema, nothing was written:"); [print("  " + x) for x in bad]
        old = [r for r in kept if r.endswith("/checklist.schema.json")]
        if old: print("The project keeps an older or edited schema. Look at it, then take the kit version: " + " ".join("--replace " + r for r in old))
        return 1
    if not a.apply:
        print("\nNothing was written. Run again with --apply to make these changes."); return 0
    if report:
        name, i = f"update-report-{version}.json", 2
        while os.path.exists(os.path.join(tgt, name)): name = f"update-report-{version}-{i}.json"; i += 1
        write(os.path.join(tgt, name), dump({"kitVersion": version, "note": "Project checkpoints with no place in the new kit, with their results", "files": report}))
        print(f"\nsaved: {name}")
    for rel, data in out.items(): write(os.path.join(tgt, rel), data)
    # the manifest keeps the old fingerprint of each kept file, so a later run still knows whether it was edited
    files = {r: (before["files"].get(r) if r in kept else h) for r, h in manifest["files"].items()}
    write(mpath, dump({**manifest, "files": {r: h for r, h in files.items() if h}}))
    print(f"\ndone: {len(out)} files written"); return 0


if __name__ == "__main__": sys.exit(main())
