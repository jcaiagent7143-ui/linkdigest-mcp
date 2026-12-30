"""One job, seven ways. Every call begins with the same text, word for word: the shop's rules, the order, the letter."""
import re, threading
from concurrent.futures import ThreadPoolExecutor
from job import RULES, job
import ai

END = "\nWork it out, then write the amount on the last line, like this: PAY 12.34"
HERE = threading.local()


class Desk:
    """Writes down every call of one round."""
    def __init__(s): s.calls = []
    def ask(s, text, effort=None):
        a, use = ai.ask(text, effort); s.calls.append(dict(asked=text, answer=a, tin=use["input_tokens"], tout=use["output_tokens"], think=use.get("reasoning_output_tokens", 0))); return a


def pay(answer):
    """The amount on the last PAY line."""
    m = re.findall(r"PAY\W*(\d[\d,]*(?:\.\d+)?)", answer); return round(float(m[-1].replace(",", "")), 2) if m else None


def plain(d, c):                                   # one call
    return pay(d.ask(job(c) + END))


def chain(d, c):                                   # prompt chaining: three fixed steps, each one gets what the step before wrote
    a = d.ask(job(c) + "\nStep 1 of 3. Do not work out any money yet. Write down the facts that count: which rule block fits, how many days, and for every piece in the letter how many, the list price, SALE or not.")
    b = d.ask(job(c) + f"\nStep 1 gave these facts:\n{a}\n\nStep 2 of 3. Do not add up yet. Write down for every line the paid price of one piece, the share that goes back, and what is added or left out by the rules.")
    return pay(d.ask(job(c) + f"\nStep 1 gave these facts:\n{a}\n\nStep 2 gave these prices and shares:\n{b}\n\nStep 3 of 3." + END))


def route(d, c):                                   # routing: first which kind of letter, then a call that sees only the rules for that kind
    a = d.ask(job(c) + "\nWhich rule block fits this letter? Answer with one word: " + ", ".join(RULES) + ".")
    kind = next((k for k in RULES if k in a.upper()), None)
    return pay(d.ask(job(c, kind) + END))


def vote(d, c):                                    # parallelization, voting: the plain call three times at once; the middle amount counts
    with ThreadPoolExecutor(3) as p: got = sorted(x for x in p.map(lambda _: pay(d.ask(job(c) + END)), range(3)) if x is not None)
    return got[len(got) // 2] if got else None


def boss(d, c):                                    # orchestrator-workers: one AI cuts the job up, others do the parts at once, one puts them together
    a = d.ask(job(c) + "\nYou lead a team. Cut this job into 2 to 4 parts that can be done at the same time by different people. Every one of them sees the rules, the order and the letter. Write one part on each line, starting with PART:")
    parts = [l.split("PART", 1)[1].lstrip(" 0123456789:.") for l in a.splitlines() if "PART" in l][:4] or [a]
    with ThreadPoolExecutor(4) as p: got = list(p.map(lambda x: d.ask(job(c) + f"\nYou do only this part of the job: {x}\nWrite your result, short and complete."), parts))
    return pay(d.ask(job(c) + "\nYour team did these parts:\n" + "\n\n".join(f"{x}\n{g}" for x, g in zip(parts, got)) + "\n\nPut them together." + END))


def judge(d, c, most=3):                           # evaluator-optimizer: one writes, another one checks and says what is wrong, at most three tries
    a = d.ask(job(c) + END)
    for _ in range(most - 1):
        v = d.ask(job(c) + f"\nA colleague answered:\n{a}\n\nCheck the answer against the rules, the order and the letter. Say what is wrong, if anything is. On the last line write only OK or NOT OK.")
        if v.strip().upper().rstrip(".").splitlines()[-1].strip("* ") == "OK": break
        a = d.ask(job(c) + f"\nYour last answer:\n{a}\n\nA colleague checked it and says:\n{v}\n" + END)
    return pay(a)


def think(d, c):                                   # no pattern: the plain call again, with the effort turned up from low to medium
    return pay(d.ask(job(c) + END, "medium"))


WAYS = {"plain": plain, "chain": chain, "route": route, "vote": vote, "boss": boss, "judge": judge, "think": think}
