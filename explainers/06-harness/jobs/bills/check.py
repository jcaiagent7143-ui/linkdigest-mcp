"""What must be true of a good table, whoever made it. It does not know the right answer."""
import csv, re, sys
from pathlib import Path

folder = Path(sys.argv[1])
table = folder / "bills.csv"
if not table.exists():
    sys.exit(print("there is no bills.csv"))
rows = [r for r in csv.reader(table.read_text().splitlines()) if r]
lines, last = rows[1:-1], rows[-1]
bills = [p.read_text() for p in folder.glob("bill-*.txt")]
there = {re.search(r"No\. (\d+)", text).group(1): text for text in bills}
named = [r[0] for r in lines]
for number in sorted(set(there) - set(named)):
    print(f"bill {number} is missing")
for number in sorted({n for n in named if named.count(n) > 1}):
    print(f"bill {number} is there twice")
for r in lines:
    if not re.fullmatch(r"2026-12-\d\d", r[1]):
        print(f"bill {r[0]}: the date {r[1]} does not look like 2026-12-05")
    if r[0] not in there:
        continue
    # Both added after a run that got past me: a wrong day, and a wrong amount on a bill without a printed sum.
    bill = there[r[0]]
    if int(r[1][-2:]) not in map(int, re.findall(r"\d+", bill.splitlines()[2])):
        print(f"bill {r[0]}: the day in {r[1]} does not stand in the bill")
    paid = re.search(r"(To pay|Paid back to you) (\d+\.\d\d)", bill)
    amount = float(paid.group(2)) if paid else sum(int(n) * float(price) for n, price in re.findall(r"(\d+) x (\d+\.\d\d)", bill))
    if abs(abs(float(r[3])) - amount) > 0.005:
        print(f"bill {r[0]}: {r[3]} is not the amount of this bill")
total = round(sum(float(r[3]) for r in lines), 2)
if last[0] != "TOTAL" or round(float(last[3]), 2) != total:
    print(f"the lines add up to {total}, the last line says {last[-1]}")
