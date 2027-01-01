"""explainers/16-luna-test: what the film and the README say comes out of the recorded answers. No AI, no web."""
import contextlib, io, json, pathlib, subprocess, sys, tempfile, unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "16-luna-test"
KEEP = {k: sys.modules.pop(k, None) for k in ("ai", "job", "exam", "look")}      # other lessons have files with the same names
PATH = list(sys.path)
sys.path.insert(0, str(HERE))
import exam, look  # noqa: E402
sys.path[:] = PATH
for k, m in KEEP.items():
    sys.modules.pop(k, None)
    if m: sys.modules[k] = m

README = (HERE / "README.md").read_text(encoding="utf-8")


def said(f, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): f(*a)
    return out.getvalue()


class Letters(unittest.TestCase):
    def test_the_letter_at_the_start(self):
        text = said(look.one, 34); self.assertIn("Delivered on: 4 December 2026\nToday: 4 January 2027\nRight: 0.00", text)
        self.assertIn("low, thought 0 tokens: WRONG", text); self.assertIn("within 14 days of delivery", text); self.assertTrue(text.rstrip().endswith("PAY 0.00"))

    def test_every_wrong_answer_on_low_has_no_thought(self):
        v = [r for r in look.LOW.values() if not r["right"]]; self.assertEqual(len(v), 19); self.assertEqual({r["think"] for r in v}, {0})
        self.assertIn("19 of 60 wrong", said(look.wrong))

    def test_all_or_nothing(self):
        text = said(look.thought); self.assertRegex(text, r"thought +33 letters +33 right"); self.assertRegex(text, r"did not +27 letters +8 right"); self.assertRegex(text, r"those 27 on medium +27 right")

    def test_four_answers_name_days_that_are_over(self):
        self.assertEqual([x.split()[:2] for x in said(look.dates).splitlines()[1:]], [["12", "9"], ["22", "31"], ["34", "31"], ["36", "8"]])

    def test_money(self):
        low, medium = said(look.money).splitlines()[1:]
        for x in ("41/60", "616.31", "63.77", "0.67 cents"): self.assertIn(x, low)
        for x in ("59/60", "0.00", "5.00", "0.82 cents"): self.assertIn(x, medium)
        for x in ("| low | 41 of 60 | none for 27 letters | 616.31 | 0.67 cents |", "| medium | 59 of 60 | some for every letter | 0.00 | 0.82 cents |"): self.assertIn(x, README)
        self.assertTrue(all(r["think"] for r in look.MEDIUM.values()))

    def test_repair_and_sorting(self):
        self.assertRegex(said(look.repair), r"54 of 60 right +3\.2x tokens"); self.assertIn("60 of 60 sorted right, on low. The longest answer: 6 tokens", said(look.sort))

    def test_wrong_words_get_help(self):
        for a in ([], ["hello"], ["60"]):
            r = subprocess.run([sys.executable, str(HERE / "look.py"), *a], capture_output=True, text=True); self.assertEqual(r.returncode, 0); self.assertIn("python3 look.py 34", r.stdout)


class Exam(unittest.TestCase):
    def test_our_ten_emails(self):
        text = said(exam.main, HERE / "cases.txt", False); self.assertRegex(text, r"low +8 of 10 right"); self.assertRegex(text, r"medium +10 of 10 right"); self.assertEqual(text.count("WRONG"), 2)

    def test_the_example_is_the_wrong_answer_of_email_9(self):
        runs = json.loads((HERE / "cases_runs.json").read_text()); task = (HERE / "cases.txt").read_text().split("\n===\n")[0]
        self.assertIn("like this: 6 January 14:30", task); self.assertTrue(exam.same(runs["9 low"]["said"], "6 January 14:30"))

    def test_small_differences_do_not_count(self):
        for a in ("6 January 14:30", "Let me see.\n**6 january 14:30.**", " 06 January 14:30 "): self.assertTrue(exam.same(a, "6 January 14:30"), a)
        for a in ("", "6 January 14:00", "16 January 14:30"): self.assertFalse(exam.same(a, "6 January 14:30"), a)

    def test_a_file_of_your_own_without_answers(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "mine.txt"; f.write_text("Which folder?\n===\nA bill from March.\n= bills\n---\nA photo.\n= photos\n")
            self.assertEqual([r for _, r in exam.read(f)], ["bills", "photos"]); self.assertTrue(exam.read(f)[0][0].startswith("Which folder?\n\nA bill")); self.assertIn("no answer", said(exam.main, f, False))

    def test_one_in_ten(self):
        self.assertAlmostEqual(.8 ** 10, .107, delta=.001); self.assertIn("11%", README)


class Levels(unittest.TestCase):
    def test_prints_the_level_each_model_starts_at(self):
        r = subprocess.run([sys.executable, str(HERE / "levels.py")], input='{"models":[{"display_name":"A","visibility":"list","default_reasoning_level":"low"},{"display_name":"B","visibility":"hide","default_reasoning_level":"high"}]}', capture_output=True, text=True)
        self.assertEqual(r.stdout.split(), ["A", "starts", "at", "low"])


if __name__ == "__main__":
    unittest.main()
