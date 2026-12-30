"""explainers/12-coding-agent: the loop ends by itself, the gate holds, an edit has to fit, the rules survive a full page. No model is asked."""
import contextlib, importlib.util, io, json, pathlib, shutil, sys, tempfile, unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "12-coding-agent"
sys.path.insert(0, str(HERE))
import mini  # noqa: E402

J = json.dumps


class CodingAgent(unittest.TestCase):
    def setUp(self):
        self.old = mini.ask, mini.FULL
        self.home = pathlib.Path(tempfile.mkdtemp()) / "cafe"; shutil.copytree(HERE / "cafe", self.home, ignore=shutil.ignore_patterns("__pycache__"))

    def tearDown(self):
        mini.ask, mini.FULL = self.old; shutil.rmtree(self.home.parent)

    def go(self, answers, allowed=lambda call: True, **more):
        """Plays the answers one after the other and keeps every page the model was shown."""
        rest, self.pages = list(answers), []
        def ask(text): self.pages.append(text); return rest.pop(0) if len(rest) > 1 else rest[0]
        mini.ask = ask
        return mini.agent("the job", self.home, allowed=allowed, say=lambda line: None, **more)

    def test_it_reads_edits_runs_and_ends_when_it_asks_for_nothing(self):
        said = self.go([J({"tool": "read", "file": "card.py"}), 'Now: {"tool": "edit", "file": "card.py", "old": "amount > 20", "new": "amount >= 20"}', J({"tool": "run", "command": "python3 -m unittest"}), "Both are fixed."])
        self.assertEqual((said, len(self.pages)), ("Both are fixed.", 4))
        self.assertIn("loyalty card", self.pages[1]); self.assertIn("amount >= 20", (self.home / "card.py").read_text()); self.assertIn("Ran 5 tests", self.pages[3])

    def test_the_gate(self):
        for free in ("python3 -m unittest", "python3 -m unittest test_till"): self.assertTrue(mini.allowed({"tool": "run", "command": free}))
        self.assertTrue(mini.allowed({"tool": "read", "file": "till.py"})); asked = []
        sys.modules["builtins"].input, real = (lambda text: asked.append(text) or "n"), input
        try:
            for call in ({"tool": "run", "command": "python3 -m unittest; rm till.py"}, {"tool": "run", "command": "python3 -m unittest\nrm till.py"}, {"tool": "run", "command": "rm till.py"}, {"tool": "edit", "file": "till.py", "old": "", "new": "x"}):
                self.assertFalse(mini.allowed(call))
        finally: sys.modules["builtins"].input = real
        self.assertEqual(len(asked), 4)

    def test_a_no_is_the_result_the_model_sees(self):
        self.go([J({"tool": "run", "command": "rm till.py"}), "Then not."], allowed=lambda call: False)
        self.assertTrue((self.home / "till.py").exists()); self.assertIn("RESULT: " + mini.NO, self.pages[1])

    def test_an_edit_has_to_fit_exactly_once_and_stay_inside(self):
        do = lambda **call: mini.do({"tool": "edit", **call}, self.home); before = (self.home / "till.py").read_text()
        self.assertIn("exactly once", do(file="till.py", old="not there", new="x")); self.assertIn("exactly once", do(file="till.py", old="menu", new="x"))
        self.assertEqual(before, (self.home / "till.py").read_text()); self.assertIn("outside", do(file="../other.py", old="", new="x")); self.assertIn("outside", do(file="/tmp/other.py", old="", new="x"))
        self.assertEqual(do(file="CHANGES.md", old="", new="card.py: why"), "Changed."); self.assertEqual((self.home / "CHANGES.md").read_text(), "card.py: why\n")

    def test_a_full_page_is_folded_and_the_rules_stay(self):
        (self.home / "RULES.md").write_text("Always say please."); mini.FULL = 1500; folded = []
        self.go([J({"tool": "read", "file": "till.py"})] * 3 + ["Done."], fold=lambda notes: folded.append(notes) or "SHORT")
        self.assertTrue(folded); self.assertIn("SHORT", self.pages[-1]); self.assertNotIn("THE JOB", self.pages[-1])
        for page in self.pages: self.assertIn("Always say please.", page)

    def test_it_stops_and_a_broken_request_is_only_a_result(self):
        self.assertIsNone(self.go([J({"tool": "read", "file": "."})])); self.assertEqual(len(self.pages), mini.MOST)
        self.go(['{"tool": "run"}', "Done."]); self.assertIn("did not work", self.pages[1])

    def test_the_table_in_the_readme_is_what_the_runs_say(self):
        spec = importlib.util.spec_from_file_location("coding_agent_count", HERE / "count.py"); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c); out = io.StringIO()
        with contextlib.redirect_stdout(out): c.table()
        self.assertIn(out.getvalue().strip(), (HERE / "README.md").read_text())


if __name__ == "__main__": unittest.main()
