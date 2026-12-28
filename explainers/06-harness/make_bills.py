"""Writes the 25 invented bills and, outside the job, the right table (the AI never sees it)."""
import json, random
from pathlib import Path

R = random.Random(7)
SHOPS = {"Corner Bakery": ["Rye bread", "Butter roll", "Apple cake", "Oat milk"], "Green Basket": ["Tomatoes 1kg", "Lemons", "Rice 2kg", "Eggs x10", "Olive oil"],
         "Paper & Pen": ["Notebook A5", "Blue pens", "Tape", "Envelopes"], "City Garage": ["Parking 2h", "Car wash", "Wiper blades"], "Lamp House": ["LED bulb", "Desk lamp", "Extension cord"]}
MONTH = "January February March April May June July August September October November December".split()
folder = Path(__file__).parent / "jobs/bills/files"
for old in folder.glob("*"):
    old.unlink()
truth, texts = {}, {}
for i in range(24):
    number, day, shop = str(4101 + i * 37), R.randint(1, 28), R.choice(list(SHOPS))
    lines, cents = [], 0
    for item in R.sample(SHOPS[shop], R.randint(2, 3)):
        n, price = R.choice([1, 1, 2, 3, 6]), R.randint(95, 2395)
        cents += n * price
        lines.append(f"{item:<16}{n} x {price / 100:.2f}")
    style = i % 6
    date = [f"{day:02}.12.2026", f"2026-12-{day:02}", f"Dec {day}, 2026", f"{day} December 2026", f"{day:02}.12.26", f"12/{day:02}/2026 (month first)"][style]
    if style in (1, 4):
        off = round(cents * 0.1)
        cents -= off
        lines.append("10% off for members")
    if i in (8, 17):
        text = [shop, f"MONEY BACK  No. {number}", date, *lines, f"Paid back to you {cents / 100:.2f}"]
        cents = -cents
    else:
        text = [shop, f"No. {number}", date, *lines]
        if style != 3:
            text.append(f"To pay {cents / 100:.2f}")
    truth[number] = {"date": f"2026-12-{day:02}", "shop": shop, "cents": cents}
    texts[number] = "\n".join(text) + "\n"
order = list(texts)
R.shuffle(order)
order.insert(19, order[4])  # one bill was photographed twice
for k, number in enumerate(order, 1):
    (folder / f"bill-{k:02}.txt").write_text(texts[number])
Path(__file__).with_name("right.json").write_text(json.dumps(truth, indent=1))
print(len(order), "files,", len(truth), "bills, total", sum(t["cents"] for t in truth.values()) / 100)
