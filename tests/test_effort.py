"""explainers/08-effort: the checker finds each broken rule, and the reader takes the answer's form."""
import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "explainers" / "08-effort"))
import rota
import tasks

GOOD = """Mon: early Lena, late Tom
Tue: early Sara, late Ben
Wed: early Mia, late Ben
Thu: early Lena, late Tom
Fri: early Ben, late Sara
Sat: early Lena, late Mia
Sun: early Tom, late Mia"""


def check(*changes):
    text = GOOD
    for a, b in changes:
        assert a in text
        text = text.replace(a, b)
    return rota.broken(rota.read(text))


class Effort(unittest.TestCase):
    def test_a_good_rota(self):
        self.assertEqual(check(), [])

    def test_every_rule_is_noticed(self):
        for rule, a, b in [(1, "Wed: early Mia, late Ben", "Wed: early Ben, late Ben"), (2, "Thu: early Lena", "Thu: early Ben"),
                           (3, "Sat: early Lena, late Mia", "Sat: early Mia, late Tom"), (4, "Sat: early Lena, late Mia", "Sat: early Mia, late Lena"),
                           (5, "Wed: early Mia", "Wed: early Tom"), (6, "Sun: early Tom", "Sun: early Ben"), (7, "Wed: early Mia, late Ben", "Wed: early Mia, late Sara"),
                           (8, "Fri: early Ben, late Sara", "Fri: early Sara, late Ben"), (9, "Sun: early Tom, late Mia", "Sun: early Mia, late Tom")]:
            self.assertIn(rule, check((a, b)), rule)

    def test_a_missing_day_or_a_stranger(self):
        self.assertEqual(check(("Sun: early Tom, late Mia", "")), [0])
        self.assertEqual(check(("Sun: early Tom", "Sun: early Anna")), [0])

    def test_each_task_has_a_question_and_a_check(self):
        for name, task in tasks.TASKS.items():
            ask, right = task(0)
            self.assertTrue(ask.strip(), name)
            self.assertIsNot(right("I am not sure."), True, name)
        self.assertIs(tasks.mine(0)[1]("It is 408."), True)
        self.assertIs(tasks.the_rota(0)[1](GOOD), True)


if __name__ == "__main__":
    unittest.main()
