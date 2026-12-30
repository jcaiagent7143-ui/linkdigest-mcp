"""explainers/11-computer-use: the orders can be filled, the loop does what it is told and stops, "done" is checked. No model, no browser."""
import contextlib, importlib.util, io, json, pathlib, sys, types, unittest, urllib.request

HERE = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "11-computer-use"
sys.path.insert(0, str(HERE))
import use  # noqa: E402


class Page:
    """As much of a browser page as the loop touches."""
    def __init__(self, said=""): self.did, self.said = [], said; self.mouse = self.keyboard = self
    def screenshot(self, path): self.did.append("look")
    def click(self, x, y): self.did.append(("click", x, y))
    def type(self, text): self.did.append(("type", text))
    def evaluate(self, code, n=None): self.did.append(("press", n)) if n else None; return "1. button \"Mon\""
    def wait_for_timeout(self, ms): pass
    def locator(self, where): return types.SimpleNamespace(text_content=lambda: self.said)


class ComputerUse(unittest.TestCase):
    def setUp(self): self.ask = use.ask
    def tearDown(self): use.ask = self.ask

    def loop(self, page, answers, way="eyes", check=False):
        rest = list(answers); use.ask = lambda text, picture="": rest.pop(0) if len(rest) > 1 else rest[0]
        with contextlib.redirect_stdout(io.StringIO()): return use.agent(page, "a table", way, check)

    def test_the_time_ordered_is_never_sold_out(self):
        for seed in range(1, 200):
            want, sold = use.order(seed); self.assertNotIn(want["time"], sold); self.assertEqual(len(sold), 2)

    def test_look_act_look_until_done(self):
        page = Page(); looks, did = self.loop(page, ['Sure: {"click": [620, 439], "on": "No, thanks"}', '{"type": "Mei"}', "hm", '{"done": true}'])
        self.assertEqual((looks, page.did), (4, ["look", ("click", 620, 439), "look", ("type", "Mei"), "look", "look"]))
        self.assertIn("unclear", did[2])
        page = Page(); self.loop(page, ['{"click": 2, "on": "Tue"}', '{"done": true}'], "labels"); self.assertEqual(page.did, [("press", 2)])

    def test_it_stops_and_done_is_a_claim(self):
        self.assertEqual(self.loop(Page(), ['{"click": [1, 1]}'])[0], use.MOST)
        self.assertEqual(self.loop(Page(""), ['{"done": true}'])[0], 1)
        self.assertEqual(self.loop(Page(""), ['{"done": true}'], check=True)[0], use.MOST)
        self.assertEqual(self.loop(Page("Booked: Mon"), ['{"done": true}'], check=True)[0], 1)

    def test_the_door_and_the_book(self):
        base, got = use.cafe(); use.ask = lambda text, picture="": 'Here: {"day": "Tue", "people": "5", "time": "18:00", "name": "Mei"}'
        with contextlib.redirect_stdout(io.StringIO()): answer = use.door("a table", base)
        self.assertEqual(got, [dict(day="Tue", people="5", time="18:00", name="Mei")]); self.assertTrue(answer["said"].startswith("Booked: Tue 18:00"))
        self.assertIn("Blue Door", urllib.request.urlopen(base).read().decode())

    def test_the_table_in_the_readme_is_what_the_runs_say(self):
        spec = importlib.util.spec_from_file_location("computer_use_compare", HERE / "compare.py"); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
        out = io.StringIO()
        with contextlib.redirect_stdout(out): c.table()
        self.assertIn(out.getvalue().strip(), (HERE / "README.md").read_text())
        for x in map(json.loads, (HERE / "runs.jsonl").read_text().splitlines()):
            self.assertEqual(x["want"], use.order(x["seed"])[0]); self.assertEqual(x["right"], x["got"] == [x["want"]])


if __name__ == "__main__": unittest.main()
