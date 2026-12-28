"""python count.py [--json] • same weights, prompts and draw code as the page."""
from collections import Counter
import json
from random import Random
from statistics import median
import sys

from choose import test
from next import again, hundred, names, table, write
from stories import DEMO, NAMES, PEOPLE, ROWS, ROTA, WORDS, opening, parse, sentence
from train import FILE, load

SETTINGS = [(0, 1), (.7, 1), (1, 1), (1.5, 1), (1, .8)]


def loops(row):
    # A repeated three-piece phrase anywhere within a single continuation.
    triples = list(zip(row, row[1:], row[2:]))
    return len(set(triples)) < len(triples)


def measure(net, letters, t, p):
    parts = parse(DEMO)
    rng = Random(19)
    completions = [write(net, parts, t, p, rng, 9)[len(parts):] for _ in range(100)]
    rng = Random(23)
    hours = {}
    for b, answer in ROTA.items():
        hits = hundred(net, parse(opening(b)), t, p, rng)
        hours[b] = hits[answer]
    batches = [names(letters, 'm', t, p, Random(i))[0] for i in range(25)]
    distinct = [len(set(batch)) for batch in batches]
    new = [len({w for w in batch if 4 <= len(w) <= 8} - set(NAMES)) for batch in batches]
    return dict(temp=t, top_p=p, mia=table(net, DEMO, t, p, Random(17).random()),
                draws100=hundred(net, parts, t, p, Random(17)),
                distinct9=len(set(map(tuple, completions))), right4800=sum(hours.values()),
                by_branch=hours, distinct20=[min(distinct), median(distinct), max(distinct)],
                new20=[min(new), median(new), max(new)])


def audit(net):
    # Decide whom to send for review BEFORE the dials alter the shares.
    result = Counter()
    detail = {}
    lookup = 0
    for b, truth in ROTA.items():
        key = parse(opening(b))
        lookup += next(row[4] for row in ROWS if row[:4] == key) == truth
        row = table(net, opening(b))["rows"][0]
        right = row["word"] == truth
        hold = row["share"] < .8
        result[("held_" if hold else "sent_") + ("right" if right else "wrong")] += 1
        detail[b] = dict(rota=truth, guess=row["word"], share=row["share"], seen=table(net, opening(b))["total"])
    return dict(review=result, branches=detail, lookup=lookup)


def report():
    net, letters = load()
    prompts = [parse(f"What did {who} order?") for who in PEOPLE] + [parse(opening(b)) for b in ROTA]
    generated = [write(net, prompt, 0, 1, Random(2), 20)[len(prompt):] for prompt in prompts]
    parts = parse(DEMO)
    example = next(((sentence(a), sentence(b)) for a,b in zip(prompts,generated) if loops(b)), None)
    return dict(repeat=example, stories=len(ROWS), unique=len(set(map(tuple, ROWS))), pieces=len(WORDS),
                words=sum(w.isalpha() for w in WORDS), practice_names=len(NAMES),
                bytes=FILE.stat().st_size, loop20=[sum(map(loops, generated)),len(prompts)],
                opening={str(t): again(net,parts,t,1,Random(2)) for t in (1,0)},
                twenty=sentence(generated[0]), after=table(net, DEMO+' tea'),
                hours={b:table(net,opening(b),0,1) for b in ("maple","east")},
                raw=names(letters,'m',0,1,Random(17))[0],
                fresh=names(letters,'m',1.5,1,Random(17),True),
                **audit(net), runs=[measure(net, letters, *s) for s in SETTINGS])


if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(report(), indent=2))
    else:
        test()
        data = report()
        for k,v in data.items():
            if k not in ("runs","branches","hours","after"):
                print(k, v)
        for b in ("maple","east"):
            print(b, data["branches"][b])
        print("Math at 0.7 • ticket",data["runs"][1]["mia"]["ticket"])
        for a in data["runs"][1]["mia"]["rows"][:3]:
            print(a["word"], a["score"], a["score"]/.7, a["share"])
        print("After tea", data["after"]["rows"][0])
        print("Mia • 100 single draws and 100 nine-piece replies per setting")
        print("Hours • 48 branches × 100 each. Names • 25 batches of 20, min / median / max")
        for r in data["runs"]:
            print(r["temp"], r["top_p"], "distinct replies",r["distinct9"],"hours right",r["right4800"],
                  "names", r["distinct20"], "new",r["new20"])
            print("  ", r["draws100"])
            print("  ", [(a["word"],round(a["share"]*100,2)) for a in r["mia"]["rows"][:3]])
        zero = data["runs"][0]["by_branch"]
        print("\nHours at zero | 100 requests per branch")
        print("Wrong every time:", sum(v == 0 for v in zero.values()), "of", len(zero))
        print("Schedule lookup:", data["lookup"], "right out of", len(zero))
        print("Temp  Top-p   Replies   Hours right   New per 20 (low/mid/high)")
        for r in data["runs"]:
            spread = " / ".join(map(str, r["new20"]))
            print(f'{r["temp"]:4}  {r["top_p"]:5}   {r["distinct9"]:7}   {r["right4800"]:11}   {spread}')
