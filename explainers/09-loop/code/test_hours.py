import unittest
from hours import closes_in, is_open


class Hours(unittest.TestCase):
    def test_open_at_the_first_minute(self): self.assertTrue(is_open(0, "08:00"))
    def test_closed_at_the_last_minute(self): self.assertFalse(is_open(0, "18:00"))
    def test_friday_night(self): self.assertTrue(is_open(4, "23:30"))
    def test_after_midnight_it_is_still_friday_night(self): self.assertTrue(is_open(5, "00:30"))
    def test_saturday_at_two_in_the_morning(self): self.assertFalse(is_open(5, "02:00"))
    def test_sunday_is_closed(self): self.assertFalse(is_open(6, "12:00"))
    def test_sunday_after_midnight(self): self.assertTrue(is_open(6, "00:59"))
    def test_monday_after_midnight(self): self.assertFalse(is_open(0, "00:30"))
    def test_closes_in(self): self.assertEqual(closes_in(0, "17:15"), 45)
    def test_closes_in_over_midnight(self): self.assertEqual(closes_in(4, "23:30"), 90)
    def test_closes_in_after_midnight(self): self.assertEqual(closes_in(5, "00:30"), 30)
    def test_closes_in_when_closed(self): self.assertEqual(closes_in(6, "12:00"), 0)


if __name__ == "__main__": unittest.main()
