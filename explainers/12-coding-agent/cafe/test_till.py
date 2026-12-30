import unittest
from till import menu, total


class Till(unittest.TestCase):
    def test_drinks_have_no_discount(self):
        self.assertEqual(total([("Espresso", 2)], card=True), total([("Espresso", 2)]))

    def test_ten_percent_off_food(self):
        self.assertEqual(total([("Ham toast", 2)], card=True), 9.00)

    def test_fifteen_percent_from_twenty_on(self):
        self.assertEqual(total([("Ham toast", 4)], card=True), 17.00)

    def test_all_the_food_counts_together(self):
        self.assertEqual(total([("Ham toast", 3), ("Carrot cake", 2)], card=True), 19.80)

    def test_price_comes_from_the_list(self):
        self.assertEqual(menu()["Flat white"][1], 4.20)


if __name__ == "__main__":
    unittest.main()
