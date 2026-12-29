"""explainers/10-swarm: the split loses nothing, answers come back in order, the key is right. No model is asked."""
import json, pathlib, sys, time, unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "10-swarm"
sys.path.insert(0, str(HERE))
import jobs, swarm  # noqa: E402


class Swarm(unittest.TestCase):
    def setUp(self): self.ask = swarm.ask
    def tearDown(self): swarm.ask = self.ask

    def test_every_note_lands_in_exactly_one_part(self):
        notes, _ = jobs.pile(1, 240)
        parts = swarm.split(notes)
        self.assertEqual(len(parts), 8)
        self.assertEqual("\n".join(parts).split("\n"), notes)
        self.assertEqual("\n".join(swarm.split(notes[:13])).split("\n"), notes[:13])

    def test_answers_are_joined_in_the_order_of_the_parts(self):
        pages = []
        def ask(text): pages.append(text); time.sleep(.03 if text.endswith("a") else 0); return text[-1]
        swarm.ask = ask
        self.assertEqual(swarm.swarm("Do it.", ["a", "b", "c", "d"], "".join), "abcd")
        self.assertEqual(sorted(pages), [f"Do it.\n\n{x}" for x in "abcd"])       # a clean page: the order and one part

    def test_late_is_later_than_promised(self):
        notes, key = jobs.pile(3, 240)
        for note in notes:
            n = int(__import__("re").search(r"\d{4}", note).group())
            days = [d for d in jobs.DAYS if d in note]
            if len(days) == 1: self.assertNotIn(n, key)                            # promised and came on the same day
        self.assertTrue(80 < len(key) < 130)
        self.assertEqual(swarm.late("1234, Monday, Tuesday, LATE\n5678, Monday, Monday, OK\n**9012** | Friday | Saturday | LATE"), [1234, 9012])

    def test_the_chain_is_followed_by_hand(self):
        number, steps, end = jobs.chain(5, 64)
        for s in steps:
            w = s.split(". ", 1)[1]; n = [int(x) for x in __import__("re").findall(r"\d+", w)]
            if w.startswith("Add"): number += n[0]
            elif "even" in w: number += n[0] if number % 2 == 0 else -n[1]
            else: number += -n[1] if number > n[0] else n[2]
        self.assertEqual(number, end)

    def test_the_table_in_the_readme_is_what_the_runs_say(self):
        import contextlib, io, importlib
        out = io.StringIO()
        spec = importlib.util.spec_from_file_location("swarm_compare", HERE / "compare.py"); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
        with contextlib.redirect_stdout(out): c.table([json.loads(l) for l in (HERE / "runs.jsonl").read_text().splitlines()])
        self.assertIn(out.getvalue().strip(), (HERE / "README.md").read_text())


if __name__ == "__main__": unittest.main()
