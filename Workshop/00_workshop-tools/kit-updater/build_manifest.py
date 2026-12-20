"""Copies update_kit.py into Workshop/00_other-repo-tools/tools/ and writes kit-manifest.json: kit version + SHA-256 of every kit file."""
import hashlib, json, os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); WS = os.path.dirname(os.path.dirname(HERE))
KIT = os.path.join(WS, "00_other-repo-tools", "tools")
version = re.search(r"WORKSHOP_VERSION = '([^']+)'", open(os.path.join(WS, "..", "version.js"), encoding="utf-8").read()).group(1)
shutil.copyfile(os.path.join(HERE, "update_kit.py"), os.path.join(KIT, "update_kit.py"))
files = {}
for d, dirs, names in os.walk(KIT):
    dirs[:] = sorted(x for x in dirs if x != "__pycache__")
    for n in names:
        rel = os.path.relpath(os.path.join(d, n), KIT).replace(os.sep, "/")
        if rel != "kit-manifest.json":
            with open(os.path.join(d, n), "rb") as fh: files[rel] = hashlib.sha256(fh.read()).hexdigest()
with open(os.path.join(KIT, "kit-manifest.json"), "w", encoding="utf-8") as fh:
    json.dump({"kitVersion": version, "files": dict(sorted(files.items()))}, fh, indent=2); fh.write("\n")
print(f"kit {version} · {len(files)} files in the manifest")
