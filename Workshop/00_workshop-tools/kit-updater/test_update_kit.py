"""Tests for update_kit.py on temporary copies of the kit. Run: python3 Workshop/00_workshop-tools/kit-updater/test_update_kit.py"""
import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile, unittest
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "00_other-repo-tools", "tools")
CL = "checklists/review/07_review-gate.json"
def load(p): return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
def save(p, d): pathlib.Path(p).write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
def grp(d): return d["subtabs"][0]["levels"][0]["groups"][0]["checkpoints"]
def tree(r): return {os.path.relpath(os.path.join(d, n), r): hashlib.sha256(pathlib.Path(d, n).read_bytes()).hexdigest() for d, _, ns in os.walk(r) for n in ns}
PASS = {"status": "pass", "evidence": "docs/gate", "checkedOn": "2026-12-01", "checkedBy": "lead"}

class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.p = os.path.join(self.tmp, "tools"); shutil.copytree(KIT, self.p, ignore=shutil.ignore_patterns("__pycache__"))
    def tearDown(self): shutil.rmtree(self.tmp)
    def path(self, r): return os.path.join(self.p, r)
    def run_kit(self, *a, code=0):
        r = subprocess.run([sys.executable, "-B", os.path.join(KIT, "update_kit.py"), self.p, *a], capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr); return r.stdout + r.stderr
    def test_preview_writes_nothing(self):
        os.remove(self.path(CL)); b = tree(self.p); self.assertIn("Nothing was written", self.run_kit()); self.assertEqual(b, tree(self.p))
    def test_result_follows_moved_id_and_new_is_open(self):
        d = load(self.path(CL)); g = grp(d); t = g[1]["title"]; g[1].update(PASS); del g[0]
        for i, c in enumerate(g, 1): c["id"] = f"1.{i}"
        save(self.path(CL), d); self.run_kit("--apply"); g = grp(load(self.path(CL)))
        self.assertEqual((g[1]["title"], g[1]["id"], {k: g[1][k] for k in PASS}), (t, "1.2", PASS)); self.assertEqual(g[0]["status"], "open")
    def test_changed_condition_reopens_and_keeps_evidence(self):
        d = load(self.path(CL)); c = grp(d)[0]; c.update(PASS); c["condition"] = "older rule"; save(self.path(CL), d)
        self.run_kit("--apply"); c = grp(load(self.path(CL)))[0]
        self.assertEqual((c["status"], c["evidence"]), ("open", "docs/gate")); self.assertIn("was pass", c["reason"])
    def test_result_without_a_place_is_saved(self):
        d = load(self.path(CL)); c = dict(grp(d)[0], id="1.99", title="OWN POINT", condition="only here", **PASS); grp(d).append(c); save(self.path(CL), d)
        self.run_kit("--apply"); r = [n for n in os.listdir(self.p) if n.startswith("update-report-")]
        self.assertEqual(len(r), 1); self.assertEqual(load(self.path(r[0]))["files"][CL][0]["evidence"], "docs/gate")
    def test_edited_and_own_files_stay_until_replace(self):
        e = self.path("structure/structure.json"); pathlib.Path(e).write_text(pathlib.Path(e).read_text() + " "); os.makedirs(self.path("versioning")); pathlib.Path(self.path("versioning/x.py")).write_text("x")
        h = tree(self.p)["structure/structure.json"]; self.assertIn("KEPT", self.run_kit("--apply")); self.run_kit("--apply")
        self.assertEqual(h, tree(self.p)["structure/structure.json"]); self.assertEqual(pathlib.Path(self.path("versioning/x.py")).read_text(), "x")
        self.run_kit("--apply", "--replace", "structure/structure.json"); self.assertNotEqual(h, tree(self.p)["structure/structure.json"])
    def test_old_unedited_file_replaced_only_with_proof(self):
        f = self.path("README.md"); pathlib.Path(f).write_text("old"); self.assertIn("KEPT", self.run_kit())
        m = load(self.path("kit-manifest.json")); m["files"]["README.md"] = hashlib.sha256(b"old").hexdigest(); save(self.path("kit-manifest.json"), m)
        self.run_kit("--apply"); self.assertNotEqual(pathlib.Path(f).read_text(), "old")
    def test_second_run_changes_nothing(self):
        d = load(self.path(CL)); grp(d)[0].update(PASS); save(self.path(CL), d); shutil.rmtree(self.path("checklists/release")); self.run_kit("--apply"); b = tree(self.p)
        self.assertIn("0 files written", self.run_kit("--apply")); self.assertEqual(b, tree(self.p))
    def test_old_schema_stops_before_writing(self):
        r = "checklists/review/checklist.schema.json"; d = load(self.path(r)); d["required"].append("gone"); save(self.path(r), d); b = tree(self.p)
        self.assertIn("--replace " + r, self.run_kit("--apply", code=1)); self.assertEqual(b, tree(self.p)); self.run_kit("--apply", "--replace", r)
    def test_refusals(self):
        m = load(self.path("kit-manifest.json")); m["kitVersion"] = "99.0.0"; save(self.path("kit-manifest.json"), m); self.assertIn("newer", self.run_kit(code=1))
        shutil.rmtree(self.path("checklists")); self.assertIn("holds no kit", self.run_kit(code=1))
        self.p = KIT; self.assertIn("itself", self.run_kit(code=1))
if __name__ == "__main__": unittest.main()
