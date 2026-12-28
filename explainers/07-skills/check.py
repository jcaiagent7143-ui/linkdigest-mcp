"""Are these our minutes? Ordinary code, no AI. Prints what is wrong, and nothing when it finds nothing."""
import re, sys
from pathlib import Path


def wrong(text):
    out, low = [], text.lower()
    if not text.lstrip().startswith("# Minutes, 4 January 2027"):
        out.append("the first line is not ours")
    heads = re.findall(r"^## (.+?)\s*$", text, re.M)
    if heads != ["Decided", "To do", "Still open"]:
        out.append("the parts are not Decided, To do, Still open")
    part = {h: p for h, p in re.findall(r"^## (.+?)\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)}
    decided = part.get("Decided", "").lower()
    if not re.search(r"7[:.]30|half past seven", decided):
        out.append("half past seven is missing")
    if re.search(r"\beight\b|\b8[:.]00|loyalty app", decided):
        out.append("something they dropped stands under Decided")
    if not re.search(r"(stamp|paper)[\w ]* cards?", decided):
        out.append("the paper cards are missing")
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in part.get("To do", "").splitlines() if l.strip().startswith("|")][2:]
    for who, what, day in (("tom", "sign", 8), ("lena", "card", 5), ("mia", "oven", 4)):
        if not any(len(r) == 3 and who in r[0].lower() and what in r[1].lower() and re.match(rf"{day} January", r[2]) for r in rows):
            out.append(f"{who}: {what} by {day} January is missing")
    if "shift" not in part.get("Still open", "").lower():
        out.append("the early shift is not under Still open")
    if len(re.findall(r"\w+", text)) > 120:
        out.append("more than 120 words")
    return out


if __name__ == "__main__":
    print("\n".join(wrong(Path(sys.argv[1]).read_text())))
