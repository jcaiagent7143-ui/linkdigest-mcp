"""python next.py "What did Mia order?" --temperature 1 --top-p 1"""
import argparse
from collections import Counter
from random import Random

from choose import choose
from stories import COUNTS, NAMES, parse, sentence
from train import load


def settings(temp, p):
    if not (0 <= temp <= 2 and 0 <= p <= 1):
        raise ValueError("Temperature runs from 0 to 2 and top-p from 0 to 1.")


def table(net, text, temp=1, p=1, ticket=0):
    settings(temp, p)
    parts = parse(text)
    scores = net.scores(parts)
    order, shares, pick = choose(scores, temp, p, ticket)
    counts = COUNTS.get(tuple(parts), {})
    total = sum(counts.values())
    rows = []
    for i, share in zip(order[:10], shares):
        word = net.pieces[i]
        rows.append(dict(word=word, score=scores[i], share=share, count=counts.get(word, 0)))
    rows.append(dict(word="All others", share=sum(shares[10:]), count=total-sum(r["count"] for r in rows)))
    return dict(rows=rows, total=total, draw=net.pieces[pick], ticket=ticket)


def write(net, prefix, temp, p, rng, length, stop=None):
    parts = list(prefix)
    for _ in range(length):
        _, _, i = choose(net.scores(parts), temp, p, rng.random())
        piece = net.pieces[i]
        if piece == stop:
            break
        parts.append(piece)
    return parts


def names(net, start, temp, p, rng, fresh=False):
    # Raw comparison uses every attempt. Shortlist rejects copies and duplicates.
    result = []
    attempts = 0
    while len(result) < 20 and attempts < (400 if fresh else 20):
        word = ''.join(write(net, start, temp, p, rng, 9, '.'))
        attempts += 1
        if not fresh or (4 <= len(word) <= 8 and word not in NAMES and word not in result):
            result.append(word)
        if fresh and (temp == 0 or p == 0):
            break
    return result, attempts


def hundred(net, parts, t, p, rng):
    scores = net.scores(parts)
    return Counter(net.pieces[choose(scores, t, p, rng.random())[2]] for _ in range(100))


def again(net, parts, t, p, rng):
    return [sentence(write(net, parts, t, p, rng, 9)[len(parts):]) for _ in range(3)]


def percent(v):
    if 0 < v < .00005:
        return "<0.01%"
    if .99995 <= v < 1:
        return ">99.99%"
    return f"{100*v:.2f}%"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    parser.add_argument("--temperature", type=float, default=1)
    parser.add_argument("--top-p", type=float, default=1)
    args = parser.parse_args()
    try:
        data = table(load()[0], args.text, args.temperature, args.top_p, Random().random())
    except ValueError as error:
        parser.exit(2, f"{error}\n")
    for r in data["rows"]:
        print(f'{r["word"]:12} {percent(r["share"]):>8}  ' + 'I'*round(36*r["share"]))
    print("Drawn:", data["draw"])
