"""The job, and the check. Change these two for your own work."""

HOW_MANY = 8
GOAL = """Write 8 headlines for the search ad of a small café.
Rules:
1. Exactly 8 lines, one headline on each line, no numbers and no bullets in front.
2. Every headline has 26 to 30 characters. Spaces count.
3. No exclamation marks.
4. No two headlines are the same.
Answer with the 8 lines only."""


def lines(answer):
    return [l.strip() for l in answer.strip().splitlines() if l.strip()]


def wrong(line, others=()):
    """What is wrong with one headline, in plain words. Empty means: good."""
    n = len(line)
    if n > 30: return f"{n} characters, {n - 30} too many"
    if n < 26: return f"{n} characters, {26 - n} too few"
    if "!" in line: return "an exclamation mark"
    if line.lower() in (o.lower() for o in others): return "we have this one already"
    if any(c.isdigit() for c in line): return "a number in it"      # added after the count: "Small Café, Big Flavor (22)" had passed
    return ""


def check(answer):
    """What is wrong with the whole answer. An empty list means: done."""
    got = lines(answer)
    bad = [f'"{l}": {w}' for i, l in enumerate(got) if (w := wrong(l, got[:i]))]
    return bad + ([f"{len(got)} lines, not {HOW_MANY}"] if len(got) != HOW_MANY else [])
