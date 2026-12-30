"""Prints what the customer takes home."""
from till import menu, total


def receipt(order, card=False):
    items = menu()
    lines = []
    for name, count in order:
        lines.append(f"{count} x {name:<24}{items[name][1] * count:>8.2f}")
    lines.append("-" * 36)
    lines.append(f"{'TOTAL' + (' (card)' if card else ''):<28}{total(order, card):>8.2f}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(receipt([("Flat white", 2), ("Carrot cake", 3)], card=True))
