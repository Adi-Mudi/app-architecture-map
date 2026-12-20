"""The one map version, read from root version.js. Every generated kit file carries it, so a project can see an upgrade."""
import os, re
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
def map_version():
    s = open(os.path.join(ROOT, "version.js"), encoding="utf-8").read()
    m = re.search(r"WORKSHOP_VERSION = '([0-9]+\.[0-9]+\.[0-9]+)'", s)
    assert m, "version.js holds no WORKSHOP_VERSION"
    return m.group(1)
