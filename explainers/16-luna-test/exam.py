"""Your own exam for a small AI: the same questions at two settings, and what each setting got right.

    python3 exam.py                 the recorded answers to our ten emails (no AI is asked)
    python3 exam.py cases.txt new   ask again, live: two calls for every case
    python3 exam.py mine.txt new    the same with your own cases

A file of cases: the task, a line with ===, then every case with its right answer behind "= ", and --- between two cases."""
import json, re, sys, time
from pathlib import Path

HERE = Path(__file__).parent
PRICE = 0.10 / 1e6, 0.50 / 1e6                # dollars for a token in and a token out, OpenAI's list for gpt-6-luna on 1 January 2027
SETTINGS = "low", "medium"


def read(file):
    task, rest = Path(file).read_text(encoding="utf-8").split("\n===\n")
    return [(f"{task}\n\n{c[:c.rindex(chr(10) + '= ')].strip()}", c[c.rindex("\n= ") + 3:].strip()) for c in ("\n" + x for x in rest.split("\n---\n"))]


def same(said, right):
    """The last line of the answer against the right one: capital letters, stars, full stops and a 0 in front don't matter."""
    tidy = lambda s: re.sub(r"\b0(\d)", r"\1", re.sub(r"[*.`]", "", s.strip().splitlines()[-1] if s.strip() else "").lower()).strip()
    return tidy(said) == tidy(right)


def main(file, new):
    cases, kept = read(file), Path(Path(file).stem + "_runs.json") if new else HERE / (Path(file).stem + "_runs.json")
    runs = json.loads(kept.read_text()) if kept.exists() else {}
    print(f"{'':3}{'right answer':18}" + "".join(f"{s:24}" for s in SETTINGS))
    for n, (text, right) in enumerate(cases, 1):
        print(f"{n:2} {right:18}", end="", flush=True)
        for s in SETTINGS:
            key = f"{n} {s}"
            if key not in runs and new:
                from ai import once
                t = time.time(); said, use = once(text, s)
                if said and use: runs[key] = dict(said=said, tin=use["input_tokens"], tout=use["output_tokens"], think=use.get("reasoning_output_tokens", 0), seconds=round(time.time() - t, 1)); kept.write_text(json.dumps(runs, indent=1))
            r = runs.get(key); print(f"{('right' if same(r['said'], right) else 'WRONG') + ', thought ' + str(r['think']) if r else 'no answer':24}", end="", flush=True)
        print()
    print()
    for s in SETTINGS:
        v = [(runs[f"{n} {s}"], right) for n, (_, right) in enumerate(cases, 1) if f"{n} {s}" in runs]
        print(f"{s:7}{sum(same(r['said'], right) for r, right in v):3} of {len(v)} right   thought in {sum(r['think'] > 0 for r, _ in v)}   ${sum(r['tin'] * PRICE[0] + r['tout'] * PRICE[1] for r, _ in v):.5f}")


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else HERE / "cases.txt", "new" in sys.argv[2:])
