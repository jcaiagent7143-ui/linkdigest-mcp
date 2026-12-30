"""The loyalty card: 10% off food, nothing off drinks. From 20.00 of food on it is 15%."""


def discount(kind, amount):
    if kind == "drink":
        return 0
    if amount > 20:
        return amount * 0.15
    return amount * 0.10
