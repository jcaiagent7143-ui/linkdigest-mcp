"""explainers/17-api-cli-mcp: the three ways give the same answer, and a stranger finds nothing. No AI; only this computer."""
import importlib.util, json, pathlib, subprocess, sys, tempfile, threading, unittest, urllib.error, urllib.request
from http.server import ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "17-api-cli-mcp"
BEST = "argmaxinc/whisperkit-coreml"


def load(name, file):
    s = importlib.util.spec_from_file_location(name, HERE / file); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m


class Shelf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api, cls.mcp = load("shelf_server", "server.py"), load("mcp_door", "mcp_door.py")
        cls.notes = cls.api.NOTES = tempfile.NamedTemporaryFile("w+", suffix=".txt")
        cls.web = ThreadingHTTPServer(("127.0.0.1", 0), cls.api.Door); cls.url = f"http://127.0.0.1:{cls.web.server_port}"; cls.mcp.API = cls.url
        threading.Thread(target=cls.web.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.web.shutdown(); cls.web.server_close(); cls.notes.close(); sys.modules.pop("mcp_door", None); sys.modules.pop("shelf_server", None)

    def get(self, path): return json.load(urllib.request.urlopen(self.url + path, timeout=10))

    def ask(self, method, **params):
        r = urllib.request.Request(self.url + "/mcp", json.dumps({"id": 1, "method": method, "params": params}).encode()); return json.load(urllib.request.urlopen(r, timeout=10))["result"]

    def cli(self, *a):
        code = (HERE / "shelf").read_text(encoding="utf-8").replace("http://127.0.0.1:8123", self.url); return subprocess.run([sys.executable, "-c", code, *a], capture_output=True, text=True, timeout=30)

    def test_the_api(self):
        a = self.get("/v3/pick?kind=automatic-speech-recognition&top=1"); self.assertEqual((a[0]["name"], a[0]["taken"], a[0]["licence"]), (BEST, 101880962, "mit")); self.assertEqual(len(self.api.SHELF), 320)

    def test_the_cli_gives_the_same(self):
        o = self.cli("pick", "automatic-speech-recognition", "--top", "1").stdout; self.assertIn(BEST, o); self.assertIn("101,880,962", o)
        self.assertIn("the most wanted models for one kind of job", self.cli("--help").stdout); self.assertIn("no such kind", self.cli("pick", "nonsense").stderr)

    def test_mcp_says_what_it_can_do_and_does_it(self):
        self.assertEqual([t["name"] for t in self.ask("tools/list")["tools"]], ["shelf_pick", "shelf_kinds"])
        r = self.ask("tools/call", name="shelf_pick", arguments={"kind": "automatic-speech-recognition", "top": 1}); self.assertIn(BEST, r["content"][0]["text"]); self.assertFalse(r["isError"])
        self.assertTrue(self.ask("tools/call", name="shelf_pick", arguments={"kind": "nonsense"})["isError"])

    def test_every_try_of_the_ai_finds_nothing(self):
        T = [l.strip() for l in (HERE / "tries.txt").read_text(encoding="utf-8").splitlines() if l.startswith("  /") and "(POST)" not in l]; self.assertGreater(len(set(T)), 50)
        for p in sorted(set(T)):
            with self.assertRaises(urllib.error.HTTPError, msg=p) as e: self.get(p)
            self.assertEqual(e.exception.code, 404, p)

    def test_the_readme_counts_right(self):
        R = (HERE / "README.md").read_text(encoding="utf-8")
        for f in ("server.py", "shelf", "mcp_door.py"): self.assertIn(f"]({f}) | {len((HERE / f).read_text(encoding='utf-8').splitlines())} |", R)
        self.assertEqual(len((HERE / "MANUAL.md").read_text(encoding="utf-8").split()), 77)


if __name__ == "__main__": unittest.main()
