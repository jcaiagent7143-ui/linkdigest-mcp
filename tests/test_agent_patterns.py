"""explainers/13-agent-patterns: the right amounts are right, every way asks what it says, the README tells what the runs say. No model is asked."""
import json, pathlib, re, subprocess, sys, tempfile, unittest
from datetime import datetime
from decimal import Decimal as D, ROUND_HALF_UP

HERE = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "13-agent-patterns"
KEEP = {k: sys.modules.pop(k, None) for k in ("ai", "job", "ways", "count")}      # other lessons have files with the same names
sys.path.insert(0, str(HERE))
import ai, job, ways  # noqa: E402
sys.path.remove(str(HERE))
for k, m in KEEP.items():
    sys.modules.pop(k, None)
    if m: sys.modules[k] = m

ROWS = [json.loads(l) for l in open(HERE / "runs.jsonl")]
W = dict(one=1, two=2, three=3, four=4, five=5, six=6)


def due(text):
    """The right amount, worked out a second time from nothing but the text the model sees."""
    order, letter = re.search(r"THE ORDER\n(.+?)\n\nTHE LETTER\n(.+)", text, re.S).groups()
    goods = {m[2]: (int(m[1]), D(m[3]), bool(m[4])) for m in re.finditer(r"(?m)^(\d+) x (.+?), list price ([\d.]+) each(, SALE)?$", order)}
    day = lambda k: datetime.strptime(re.search(k + r": (.+)", order)[1], "%d %B %Y"); member = "Member: yes" in order
    paid = lambda n: goods[n][1] * (D("0.9") if member and not goods[n][2] else 1)
    name = lambda s: next(n for n in goods if s in (n, n + "s", re.sub(r"^(bag|tin)", r"\1s", n)))
    hit = {}
    for x in re.split(r", | and ", re.search(r"(?:Broken are: |I did not get |sending back |and I needed )(.+?)(?:\.| for a birthday)", letter)[1]):
        w = x.split()
        if w[0] == "the": hit[name(" ".join(w[1:]))] = 1
        elif w[0] in ("both", "all"): n = name(" ".join(w[1 if w[0] == "both" else 2:])); hit[n] = goods[n][0]
        else: hit[name(" ".join(w[3:]))] = W[w[0]]
    since, late, all_ = (day("Today") - day("Delivered on")).days, (day("Delivered on") - day("Promised for")).days, sum(k * paid(n) for n, k in hit.items())
    if "Broken are" in letter: r = (all_ if since <= 7 else all_ / 2) + (5 if sum(hit.values()) >= 4 else 0)
    elif "did not get" in letter: r = all_ / 2 if "I will keep them" in letter else all_ + D("4.5")
    elif "sending back" in letter:
        opened = {name(m[0].lower() + m[1:]) for m in re.findall(r"\(([^:()]+): I opened", letter)}
        r = sum(k * paid(n) for n, k in hit.items() if not goods[n][2] and n not in opened) * (1 if since <= 14 else D("0.7") if since <= 30 else 0)
    else: r = sum(goods[n][0] * paid(n) for n in goods if not goods[n][2]) * min(D("0.15"), D("0.03") * max(0, late - 2))
    return float(D(r).quantize(D("0.01"), ROUND_HALF_UP))


class AgentPatterns(unittest.TestCase):
    def play(self, way, answers, i=0):
        """One round with answers written by us; keeps what was asked."""
        rest, self.asked = list(answers), []
        def ask(text, effort=None): self.asked.append((text, effort)); return (rest.pop(0) if len(rest) > 1 else rest[0]), dict(input_tokens=1, output_tokens=1)
        real, ways.ai.ask = ways.ai.ask, ask
        try: return ways.WAYS[way](ways.Desk(), job.make(i))
        finally: ways.ai.ask = real

    def test_the_right_amounts(self):
        for i in range(60): self.assertAlmostEqual(job.make(i)["due"], due(job.job(job.make(i))), delta=.011, msg=i)

    def test_every_call_begins_with_the_same_page(self):
        page = job.job(job.make(0))
        for way in ways.WAYS:
            self.play(way, ["PART: a\nPART: b\nBROKEN\nPAY 1.00"])
            for k, (text, _) in enumerate(self.asked):
                if (way, k) != ("route", 1): self.assertTrue(text.startswith(page), way)

    def test_what_each_way_does(self):
        self.assertEqual((self.play("plain", ["So.\nPAY 1,012.50"]), len(self.asked), self.asked[0][1]), (1012.5, 1, None))
        plain = self.asked[0][0]; self.assertEqual((self.play("think", ["PAY 2.00"]), self.asked), (2.0, [(plain, "medium")]))
        self.assertEqual((self.play("chain", ["facts", "prices", "PAY 3.00"]), len(self.asked)), (3.0, 3)); self.assertIn("facts", self.asked[2][0]); self.assertIn("prices", self.asked[2][0])
        self.assertEqual(self.play("route", ["BROKEN", "PAY 4.00"]), 4.0); self.assertIn("BROKEN (", self.asked[1][0]); self.assertNotIn("LATE (", self.asked[1][0])
        self.assertEqual((self.play("vote", ["PAY 9.00", "PAY 1.00", "PAY 5.00"]), len(self.asked)), (5.0, 3))
        self.assertEqual((self.play("boss", ["PART: a\nPART: b", "x", "y", "PAY 6.00"]), len(self.asked)), (6.0, 4))
        self.assertEqual((self.play("judge", ["PAY 1.00", "Fine.\nOK"]), len(self.asked)), (1.0, 2))
        self.assertEqual((self.play("judge", ["PAY 1.00", "No.\nNOT OK", "PAY 7.00", "OK"]), len(self.asked)), (7.0, 4))
        self.assertEqual((self.play("judge", ["PAY 1.00", "NOT OK"]), len(self.asked)), (None, 5))

    def test_the_runs(self):
        for way in ways.WAYS: self.assertEqual(sorted(r["letter"] for r in ROWS if r["way"] == way), list(range(60)), way)
        for r in ROWS:
            self.assertEqual(r["due"], job.make(r["letter"])["due"]); self.assertEqual(r["right"], r["got"] is not None and abs(r["got"] - r["due"]) < .015); self.assertEqual(len(r["talk"]), r["calls"])
            if r["way"] in ("plain", "think", "chain", "boss", "route"): self.assertEqual(ways.pay(r["talk"][-1]["answer"]), r["got"])

    def test_the_readme_says_what_the_runs_say(self):
        text = (HERE / "README.md").read_text(); out = subprocess.run([sys.executable, "result.py"], cwd=HERE, capture_output=True, text=True).stdout.strip()
        self.assertIn(out, text); self.assertIn("thought 33 times: 33 right. It did not 27 times: 8 right.", out); self.assertIn("Those 27 letters again, effort medium: 27 right.", out)

    def test_the_programs_run_from_any_folder(self):
        run = lambda *a: subprocess.run([sys.executable, *a], cwd=away, capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as away:
            ours = run(str(HERE / "result.py")); self.assertEqual(ours.returncode, 0, ours.stderr); self.assertIn("plain, medium effort    29    30     59", ours.stdout)
            table = run(str(HERE / "count.py"), "table"); self.assertEqual(table.returncode, 0, table.stderr); self.assertIn("judge  right 54 of 60", table.stdout)
            (pathlib.Path(away) / "mine.jsonl").write_text("".join(json.dumps(r) + "\n" for r in ROWS if r["letter"] < 5))      # a named file belongs to the folder the person stands in
            mine = run(str(HERE / "result.py"), "mine.jsonl"); self.assertEqual(mine.returncode, 0, mine.stderr); self.assertNotEqual(mine.stdout, ours.stdout); self.assertIn("one plain call", mine.stdout)
            self.assertNotEqual(run(str(HERE / "result.py"), "nowhere.jsonl").returncode, 0)

    def test_nothing_private(self):
        for f in HERE.iterdir():
            if f.is_file(): self.assertIsNone(re.search(r"/Users/|sk-[A-Za-z0-9]{12}|@gmail", f.read_text()), f.name)


if __name__ == "__main__": unittest.main()
