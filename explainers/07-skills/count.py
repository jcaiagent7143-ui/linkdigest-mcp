"""The honest numbers. Same model, same meeting, many times.

    python3 count.py work 10      with the skill and without it: how many minutes are ours, line for line?
    python3 count.py choose 3     ten ways to ask, four ways to write the head of the card: is it opened?
    python3 count.py new 3        the first and the improved card, with ten questions nobody has seen
"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import check, skills

ASKED = ["Clean up what we said this morning for the team.", "Write the minutes of this meeting.", "Who has to do what after this call?",
         "Mia was ill today. What does she need to know from this?", "Here's the stand-up. Make it tidy.", "Put this talk into our usual format.",
         "Can you turn this recording into something I can send round?", "What did we decide?", "Notes from the call, please.",
         "Make a short record of this conversation."]
# Ten more that the first card had never been tried on. I wrote them together with the improved card, after reading what the first card had missed.
NEW = ["Sum up for Lena what she missed in our talk.", "Did we agree on a date? Look at this.", "Turn this chat from the morning into something tidy.",
       "What are my jobs after this talk?", "I recorded our stand-up. Please write it up.", "Give me the outcome of this discussion.",
       "What is still open from today?", "Make this readable for people who were not there.", "Please do the usual with this recording.",
       "Who said they would order the cards?"]
HEADS = {
    "vague": ("doc-helper", "Helps with documents."),
    "short": ("meeting-minutes", "Writes meeting minutes."),
    "full": ("meeting-minutes", None),
    "name only": ("meeting-minutes", ""),
    "improved": ("meeting-minutes", None),
}
MORE = " Also use for any question about such a talk: what was decided, who does what, what somebody missed."
LOG = Path("runs.jsonl")


def note(**row):
    with LOG.open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(row.get("way"), row.get("asked", "")[:40], row.get("opened", ""), row.get("wrong", ""), flush=True)


def work(way):
    talk, all_ = Path("talk.txt").read_text(), skills.cards()
    name, text = skills.work("Clean up what we said this morning for the team.", talk, all_ if way == "with" else {})
    note(way=way, opened=name, wrong=check.wrong(text), text=text)


def choose(way, asked, set_="first"):
    name, line = HEADS[way]
    all_ = skills.cards()
    card = all_.pop("meeting-minutes")
    if way == "name only":
        all_ = {n: {**c, "description": ""} for n, c in all_.items()}
    if way == "full":
        line = card["description"].replace(MORE, "")
    all_[name] = {**card, "name": name, "description": card["description"] if line is None else line}
    all_ = dict(sorted(all_.items()))
    got = skills.choose(asked, all_)
    note(way=way, set=set_, asked=asked, opened=got, right=got == name)


if __name__ == "__main__":
    n = int(sys.argv[2])
    with ThreadPoolExecutor(3) as pool:
        if sys.argv[1] == "work":
            jobs = [pool.submit(work, w) for _ in range(n) for w in ("without", "with")]
        elif sys.argv[1] == "new":
            jobs = [pool.submit(choose, w, a, "new") for _ in range(n) for a in NEW for w in ("vague", "full", "improved")]
        else:
            jobs = [pool.submit(choose, w, a) for _ in range(n) for a in ASKED for w in ("vague", "short", "full", "name only")]
        for j in jobs:
            j.result()
    rows = [json.loads(l) for l in LOG.read_text().splitlines()]
    for w in ("without", "with"):
        r = [x for x in rows if x["way"] == w]
        if r: print(w, "all ours:", sum(not x["wrong"] for x in r), "of", len(r))
    for s in ("first", "new"):
        for w in HEADS:
            r = [x for x in rows if x["way"] == w and x.get("set", "first") == s]
            if r: print(s, "questions,", w, "card opened:", sum(x["right"] for x in r), "of", len(r))
