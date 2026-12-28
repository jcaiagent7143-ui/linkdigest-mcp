"""Next week's rota for a small café, and the plain code that checks it. No AI in here.

    python3 rota.py            how many of all possible rotas keep every rule?
    python3 rota.py plan.txt   which rules does this rota break?
"""
import itertools, re, sys

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
TEAM = ["Mia", "Tom", "Lena", "Ben", "Sara"]
RULES = """Every day has one early shift and one late shift, with one person on each.
1. Nobody works both shifts of one day.
2. After a late shift nobody works the early shift of the next day.
3. Everybody works at least 2 and at most 3 shifts in the week.
4. Lena works early shifts only.
5. Tom is away on Tuesday and Wednesday.
6. Ben does not work on Saturday or Sunday.
7. Mia and Sara never work on the same day.
8. Sara works the late shift on Friday.
9. Tom has exactly one early shift."""
ASK = f"""Make next week's rota for our café. The team: {", ".join(TEAM)}.
{RULES}
Answer with seven lines and nothing else, in this form:
Mon: early NAME, late NAME"""


def broken(plan):
    """plan = {"Mon": ("Mia", "Tom"), ...}; answers with the numbers of the rules it breaks (0 = not a complete rota)."""
    if set(plan) != set(DAYS) or any(n not in TEAM for p in plan.values() for n in p):
        return [0]
    out, week = set(), [plan[d] for d in DAYS]
    n = {t: sum(p.count(t) for p in week) for t in TEAM}
    if any(e == l for e, l in week): out.add(1)
    if any(week[i][1] == week[i + 1][0] for i in range(6)): out.add(2)
    if any(not 2 <= n[t] <= 3 for t in TEAM): out.add(3)
    if any(l == "Lena" for _, l in week): out.add(4)
    if "Tom" in week[1] + week[2]: out.add(5)
    if "Ben" in week[5] + week[6]: out.add(6)
    if any("Mia" in p and "Sara" in p for p in week): out.add(7)
    if week[4][1] != "Sara": out.add(8)
    if sum(e == "Tom" for e, _ in week) != 1: out.add(9)
    return sorted(out)


def read(text):
    rows = re.findall(r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun)\w*\W+early\W+(\w+)\W+late\W+(\w+)", text, re.I)
    return {d.title(): (e.title(), l.title()) for d, e, l in rows}


def count():
    good = 0
    def go(i, week, n):
        nonlocal good
        if i == 7:
            good += not broken(dict(zip(DAYS, week))); return
        for e, l in itertools.permutations(TEAM, 2):
            if n[e] == 3 or n[l] == 3 or l == "Lena" or (week and week[-1][1] == e): continue
            m = dict(n); m[e] += 1; m[l] += 1
            go(i + 1, week + [(e, l)], m)
    go(0, [], dict.fromkeys(TEAM, 0))
    return good


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print("Rules broken:", broken(read(open(sys.argv[1]).read())) or "none")
    else:
        g = count(); print(f"{g:,} of {20 ** 7:,} rotas keep every rule")
