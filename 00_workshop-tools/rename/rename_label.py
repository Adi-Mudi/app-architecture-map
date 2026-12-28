import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LOG = os.path.join(HERE, "renames.json")


def folder(ws):
    with open(os.path.join(ROOT, "workshops.json"), encoding="utf-8") as f:
        w = [x for x in json.load(f)["workshops"] if x["id"] == ws]
    return os.path.join(ROOT, w[0]["menu"].split("/")[0]) if w else None


def files(ws):
    out = []
    if folder(ws) is None:
        return out
    for d, _, fs in os.walk(folder(ws)):
        out += [os.path.join(d, f) for f in fs if f.endswith(".json")]
    return sorted(out)


def log():
    with open(LOG, encoding="utf-8") as f:
        return json.load(f)


def rename(ws, old, new):
    n = 0
    for p in files(ws):
        with open(p, encoding="utf-8") as f:
            s = f.read()
        if old in s:
            with open(p, "w", encoding="utf-8") as f:
                f.write(s.replace(old, new))
            n += 1
    d = log()
    d.setdefault(ws, [])
    if [old, new] not in d[ws]:
        d[ws].append([old, new])
    with open(LOG, "w", encoding="utf-8") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print(f"{ws}: {old!r} -> {new!r} in {n} files")


def leftovers():
    out = []
    for ws, pairs in log().items():
        for p in files(ws):
            with open(p, encoding="utf-8") as f:
                s = f.read()
            for old, new in pairs:
                if old in s:
                    out.append(f"{os.path.relpath(p, ROOT)}: old name {old!r} is still used; the name is now {new!r}")
    return out


if __name__ == "__main__":
    if len(sys.argv) == 4:
        rename(*sys.argv[1:])
    else:
        bad = leftovers()
        for x in bad:
            print(x)
        print(f"old names left: {len(bad)}")
        sys.exit(1 if bad else 0)
