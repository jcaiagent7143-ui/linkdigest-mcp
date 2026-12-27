"""python ask.py "The lamp is above the speaker. It flickers." """
import argparse
from model import inspect, load


def show(row):
    words, weights = row["words"], row["shares"]
    print(f'{words[row["ask"]]} asks  ->  {row["answer"]}')
    for i, w in enumerate(words):
        if i >= len(weights):
            print(f"{w:10}  later")
            continue
        bar = "I" * round(24 * weights[i])
        share = f"{100*weights[i]:.2f}%"
        if 0 < weights[i] < .00005:
            share = "<0.01%"
        print(f"{w:10} {share:>8}  {bar}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("note")
    args = p.parse_args()
    try:
        show(inspect(load(), args.note))
    except ValueError as error:
        p.exit(2, f"{error}\n")
