"""Recursive self-improvement on a job you can check by hand: customer messages go into the right box.
Standard library only.
    python desk.py        the race from the video (about a second)
    python desk.py all    101 races with 300 and with 40 practice messages (a few minutes)"""
import multiprocessing, random, statistics, sys
from collections import Counter
from loop import improve
from messages import ALL

BOXES = ["delivery", "refund", "account", "product"]

# THE ANSWER: a list of rules, (word, box) -> points. The box with the most points wins.
def sort_it(rules, text):
    points = {box: sum(rules.get((word, box), 0) for word in text.split()) for box in BOXES}
    top = max(points.values())
    return max(BOXES, key=points.get) if top > 0 else None

# THE TEST: how many messages land in the right box?
def score(rules, messages):
    return sum(sort_it(rules, text) == box for box, text in messages)

# THE IMPROVER: it makes one new version of the rules. Its habits say how it works.
HABITS = {"mistakes": .05,   # how often it looks at a message that went wrong
          "answer": .25,     # how often it looks up the right box
          "special": .05,    # how often it takes the word that is typical for this box
          "changes": 1.0}    # how many rules it touches in one go

def make_change(messages, r):
    seen = {box: Counter(w for b, t in messages if b == box for w in set(t.split())) for box in BOXES}
    typical = lambda word, box: 2 * seen[box][word] - sum(seen[b][word] for b in BOXES)
    def change(rules, habits):
        new = dict(rules)
        for _ in range(max(1, round(habits["changes"]))):
            pool = messages
            if r.random() < habits["mistakes"]:
                pool = [m for m in messages if sort_it(rules, m[1]) != m[0]] or messages
            box, text = r.choice(pool)
            if r.random() >= habits["answer"]: box = r.choice(BOXES)
            words = text.split()
            word = max(words, key=lambda w: typical(w, box)) if r.random() < habits["special"] else r.choice(words)
            if r.random() < .15 and new: new.pop(r.choice(sorted(new)))
            else: new[word, box] = r.choice([1, 2, 3])
            change.last = (text, word, box, new.get((word, box)))
        return new
    return change

# THE RECURSIVE PART: the improver changes one of its own habits.
def make_rewrite(r):
    def rewrite(habits):
        new = dict(habits); name = r.choice(list(new))
        if name == "changes": new[name] = min(6, max(1, new[name] * r.choice([.6, 1.6])))
        else: new[name] = min(1, max(0, new[name] + r.choice([-.3, .3])))
        return new
    return rewrite

def run(seed, recursive, practice=300, tries=1000, watch=None):
    r = random.Random(seed); messages = ALL[:]; r.shuffle(messages)
    exam, train = messages[:100], messages[100:100 + practice]        # the loop never sees the exam
    rewrite = make_rewrite(r) if recursive else (lambda habits: habits)
    change = make_change(train, r)
    w = watch and (lambda *a: watch(change, train, exam, *a))
    rules, habits, best = improve({}, HABITS, change, rewrite, lambda x: score(x, train), tries, w)
    return 100 * best / practice, score(rules, exam), habits

def one(job): return run(*job)

if __name__ == "__main__":
    if sys.argv[1:] != ["all"]:
        for recursive in (False, True):
            practice, exam, habits = run(73, recursive, tries=200)
            print(f"{'improves itself' if recursive else 'stays the same '}  practice {practice:.0f}%   exam {exam} of 100   habits {habits}")
        sys.exit()
    print("101 runs each, the middle result. Practice = messages it learned from. Exam = 100 new messages.")
    with multiprocessing.Pool() as pool:
        for practice in (300, 40):
            for tries in (200, 1000):
                for recursive in (False, True):
                    X = pool.map(one, [(s, recursive, practice, tries) for s in range(101)])
                    print(f"{practice} practice messages, {tries:4} tries, {'improves itself' if recursive else 'stays the same '}:"
                          f"  practice {statistics.median(x[0] for x in X):.0f}%   exam {statistics.median(x[1] for x in X):.0f}%", flush=True)
