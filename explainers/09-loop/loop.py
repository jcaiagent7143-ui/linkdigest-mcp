"""A loop: goal, work, check, keep what is good, again. And a stop."""
import subprocess
from job import GOAL, HOW_MANY, lines, wrong

MOST = 6                                              # the stop


def ask(text):
    return subprocess.run(["./ai.sh"], input=text, capture_output=True, text=True).stdout.strip()


def loop(say=print):
    good, text = [], GOAL
    for turn in range(1, MOST + 1):
        notes = []
        for line in lines(ask(text)):                 # work
            why = wrong(line, good)                   # check
            if why: notes.append(f'"{line}": {why}')
            elif len(good) < HOW_MANY: good.append(line)      # keep
        say(f"\nTurn {turn}: {len(good)} of {HOW_MANY} good")
        for n in notes: say("   " + n)
        if len(good) == HOW_MANY: return good, turn   # done
        text = (f"{GOAL}\n\nThese are good, keep them:\n" + "\n".join(good) + "\n\nThese were wrong:\n" + "\n".join(notes)
                + f"\n\nWrite {HOW_MANY - len(good)} new ones. Send only the new lines.")
    return good, 0                                    # stopped: a person looks


if __name__ == "__main__":
    good, turn = loop()
    print("\n" + "\n".join(f"{len(l)}  {l}" for l in good))
    print(f"\nDone after {turn} turns." if turn else f"\nStopped after {MOST} turns. Not done.")
