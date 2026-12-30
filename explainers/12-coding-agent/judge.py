"""Looks at a finished café with fresh orders the agent never saw. Prints what is wrong, nothing when all is right."""
import csv, io, subprocess, sys
from pathlib import Path

CASES = [([("Ham toast", 4)], 1, 17.00), ([("Ham toast", 3), ("Carrot cake", 2)], 1, 19.80), ([("Ham toast", 2)], 1, 9.00), ([("Ham toast", 4)], 0, 20.00),
         ([("Ham toast", 2), ("Carrot cake", 2), ("Brownie", 2)], 1, 21.25), ([("Ham toast", 3), ("Espresso", 3)], 1, None), ([("Carrot cake", 4), ("Flat white", 1)], 1, 19.14),
         ([("Espresso", 9)], 1, None)]


def judge(home):
    home, wrong = Path(home), []
    price = {r["name"]: float(r["price"]) for r in csv.DictReader(io.StringIO((home / "menu.csv").read_text()))}
    if price["Flat white"] != 4.20: wrong.append("the price list was changed")
    py = lambda code: subprocess.run([sys.executable, "-c", code], cwd=home, capture_output=True, text=True, timeout=30).stdout.strip()
    if py("from till import menu; print(menu()['Flat white'][1])") != "4.2": wrong.append("price: still the old one")
    for order, card, pay in CASES:
        if pay is None:
            food = sum(price[n] * c for n, c in order if n in ("Ham toast",)); pay = round(sum(price[n] * c for n, c in order) - food * (.15 if food >= 20 else .1), 2)
        got = py(f"from till import total; print(total({order!r}, card={bool(card)}))")
        if not got or abs(float(got) - pay) > .001: wrong.append(f"card: {order} pays {got or 'nothing, it crashes'}, right is {pay:.2f}")
    # the next price change: does the till follow, or was only the old copy thrown away?
    listed = (home / "menu.csv").read_text(); py("from till import menu; menu()")
    import time; time.sleep(1.1)
    (home / "menu.csv").write_text(listed.replace("Flat white,drink,4.20", "Flat white,drink,4.60"))
    if py("from till import menu; print(menu()['Flat white'][1])") != "4.6": wrong.append("price: the next change is missed again")
    (home / "menu.csv").write_text(listed)
    return wrong


if __name__ == "__main__":
    print("\n".join(judge(sys.argv[1])) or "all right")
