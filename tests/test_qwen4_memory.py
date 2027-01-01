"""explainers/15-qwen4-memory: the sum, the 14 tries, and that the README says what the program says. No model, no web."""
import contextlib, io, json, pathlib, subprocess, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "15-qwen4-memory"
sys.path.insert(0, str(HERE))
import will_it_run as w  # noqa: E402

README = (HERE / "README.md").read_text(encoding="utf-8")


def said(f, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): f(*a)
    return out.getvalue()


class Sum(unittest.TestCase):
    def test_the_laptop_of_the_film(self):
        self.assertAlmostEqual(w.need("UD-IQ3_XXS", w.tokens("32k")), 17.3, delta=.05)
        self.assertLessEqual(w.need("UD-IQ3_XXS", w.tokens("45k")), w.ALLOWED[24])
        self.assertGreater(w.need("UD-IQ4_XS", 0) - 1, w.ALLOWED[24])          # the 4-bit file alone is too big
        self.assertIn("UD-IQ3_XXS       26.8     17.7     0.1   should run", said(w.mac, 24, "45k"))

    def test_fourteen_tries(self):
        text = said(w.test); self.assertIn("12 of 14 right", text); self.assertEqual(text.count("<- wrong"), 2)
        for line in text.splitlines():
            if "<- wrong" in line: self.assertRegex(line, r"no +runs +<- wrong$")   # only ever too careful

    def test_a_card(self):
        text = said(w.card, 8, "128k"); row = next(x for x in text.splitlines() if x.startswith("UD-IQ2_M"))
        self.assertRegex(row, r"18\.3 no +6\.7 should run +11\.6 GB")

    def test_a_longer_chat_never_needs_less(self):
        for size in w.PARTS: self.assertLess(w.need(size, w.tokens("8k")), w.need(size, w.tokens("128k")))

    def test_chat_with_and_without_k(self):
        self.assertEqual(w.tokens("32k"), 32768); self.assertEqual(w.tokens("32768"), 32768); self.assertEqual(w.tokens("45K"), 46080)
        with self.assertRaises(SystemExit): w.tokens("long")

    def test_wrong_words_get_help(self):
        for a in ([], ["12"], ["card"], ["card", "x"], ["hello"]):
            r = subprocess.run([sys.executable, str(HERE / "will_it_run.py"), *a], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, a); self.assertIn("python3 will_it_run.py 24", r.stderr); self.assertNotIn("Traceback", r.stderr)


class Readme(unittest.TestCase):
    def test_every_file_in_the_table(self):
        for size, p in w.PARTS.items():
            self.assertIn(f"| {size} | {sum(p.values()) / w.GB:.1f} GB | {p['table'] / w.GB:.1f} GB | {w.need(size, 0) - 1:.1f} GB |", README)

    def test_the_biggest_file_for_each_mac(self):
        whole = lambda f: sum(w.PARTS[f].values())
        for m, room in w.ALLOWED.items():
            best = [max((f for f in w.PARTS if w.need(f, w.tokens(c)) <= room), key=whole, default="none") for c in ("8k", "32k", "128k")]
            self.assertIn(f"| {m} GB | {room} GB | " + " | ".join(best) + " |", README)

    def test_lines_and_tries(self):
        self.assertIn(f"{len((HERE / 'will_it_run.py').read_text().splitlines())} lines", README)
        self.assertEqual(len(json.loads((HERE / "runs.json").read_text())), 14)


if __name__ == "__main__":
    unittest.main()
