"""explainers/09-loop: the check, the loop's stop, and that good lines are kept. No model is asked."""
import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "explainers" / "09-loop"))
import job
import loop

GOOD = [f"{w} coffee and a warm seat" for w in ("Fresh", "Sweet", "Black", "Quick", "Early", "Quiet", "Small", "Large")]


class Loop(unittest.TestCase):
    def setUp(self): self.asked = []

    def play(self, *answers):
        answers = list(answers)
        def ask(text): self.asked.append(text); return answers.pop(0) if answers else ""
        old, loop.ask = loop.ask, ask
        try: return loop.loop(lambda text: None)
        finally: loop.ask = old

    def test_the_check_says_what_is_wrong(self):
        self.assertEqual(job.wrong(GOOD[0]), "")
        self.assertEqual(job.wrong("x" * 31), "31 characters, 1 too many")
        self.assertEqual(job.wrong("x" * 24), "24 characters, 2 too few")
        self.assertIn("exclamation", job.wrong("Fresh coffee and warm seats!"))
        self.assertIn("already", job.wrong(GOOD[0].upper(), GOOD))
        self.assertEqual(job.wrong("Small Café, Big Flavor (22)"), "a number in it")
        self.assertEqual(job.check("\n".join(GOOD)), [])
        self.assertEqual(job.check("\n".join(GOOD[:7])), ["7 lines, not 8"])

    def test_done_at_the_first_turn(self):
        self.assertEqual(self.play("\n".join(GOOD)), (GOOD, 1))

    def test_good_lines_stay_and_only_the_rest_is_asked_for(self):
        good, turn = self.play("\n".join(GOOD[:6] + ["too short", "x" * 40]), "\n".join(GOOD[6:]))
        self.assertEqual((good, turn), (GOOD, 2))
        self.assertIn("Write 2 new ones", self.asked[1])
        self.assertIn('"too short": 9 characters, 17 too few', self.asked[1])
        self.assertIn(GOOD[5], self.asked[1])

    def test_it_stops(self):
        good, turn = self.play(*["too short"] * 50)
        self.assertEqual((good, turn, len(self.asked)), ([], 0, loop.MOST))

    def test_never_more_than_asked_for(self):
        self.assertEqual(self.play("\n".join(GOOD + ["Later coffee and a warm seat"])), (GOOD, 1))


class Counts(unittest.TestCase):
    def test_the_readme_says_what_the_runs_say(self):
        import json
        here = pathlib.Path(job.__file__).parent; page = (here / "README.md").read_text()
        rows = [json.loads(l) for l in (here / "runs.jsonl").read_text().splitlines()]
        for way in ("plain", "itself2", "again", "told", "keep"):
            v = [r["really"] for r in rows if r["way"] == way]
            self.assertIn(f"{sum(v)} of {len(v)} |", next(l for l in page.splitlines() if l.startswith("|") and f"`{way}`" in l), way)
        for r in rows: self.assertEqual(r["really"], not r["wrong"][-1])


if __name__ == "__main__":
    unittest.main()
