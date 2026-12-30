"""A small coding agent: the loop, three tools, a gate, a memory. No packages.   python3 mini.py cafe "The till still says 3.80. Fix it." """
import json, os, re, subprocess, sys
from pathlib import Path

MOST = 40                                    # turns, then it stops
FULL = int(os.environ.get("FULL", 60000))    # letters on the page, then the old part is folded into a summary
FREE = r"python3 -m unittest( [\w.]+)*"      # the only command that runs without asking you
NO = os.environ.get("NO", "The person said no. Don't get the same thing done in another way. Go on with the rest, and say at the end what is still open.")
NEXT = "The program is waiting for your next JSON object. Only when the job is done and checked: plain words instead, and it stops."
TOOLS = """You are the head of a program, and the program is your hands. It reads what you write, does it on the real files,
and shows you what came out. You write one JSON object at a time. This is all it can do:
{"tool": "read", "file": "a.py"}                       what stands in it ("." shows the names of all files)
{"tool": "edit", "file": "a.py", "old": "exactly what stands there", "new": "what shall stand there"}   ("old": "" adds at the end)
{"tool": "run", "command": "python3 -m unittest"}      what the computer prints"""


def ask(text):                               # the model: text in, text out
    return subprocess.run(os.environ.get("AI", "python3 ai.py"), shell=True, input=text, capture_output=True, text=True).stdout.strip()


def allowed(call):                           # the gate: ordinary code and you, never the model
    if call["tool"] == "read" or re.fullmatch(FREE, call.get("command", "")): return True
    return input(f"   {json.dumps(call)[:400]}\n   Allow this? y/n ").strip() == "y"


def do(call, home):                          # the hands
    if call["tool"] == "run":
        r = subprocess.run(call["command"], shell=True, cwd=home, capture_output=True, text=True, timeout=60)
        return (r.stdout + r.stderr).strip()[-3000:] or "(it printed nothing)"
    file = (home / call["file"]).resolve()
    if home.resolve() not in [file, *file.parents]: return "That file is outside the project."
    if file.is_dir(): return "  ".join(sorted(p.name for p in file.iterdir()))
    text = file.read_text() if file.exists() else ""
    if call["tool"] == "read": return text or "There is no such file, or it is empty."
    if call["old"] and text.count(call["old"]) != 1: return "Nothing changed: 'old' has to stand in the file exactly once."
    file.write_text(text.replace(call["old"], call["new"]) if call["old"] else text + call["new"] + "\n")
    return "Changed."


def fold(notes):                             # the memory: old notes become a short summary
    return "SUMMARY OF WHAT HAPPENED\n" + ask("Sum up these notes in at most 80 words: the job, what is done, what is open.\n\n" + "\n\n".join(notes))


def agent(job, home, allowed=allowed, fold=fold, say=print):
    page = ["THE JOB\n" + job]
    for turn in range(1, MOST + 1):
        if sum(map(len, page)) > FULL: page = [fold(page[:-2])] + page[-2:]; say("   (page full: folded)")
        rules = (home / "RULES.md").read_text() if (home / "RULES.md").exists() else ""      # read again every time, never folded
        said = ask("\n\n".join([TOOLS, rules, *page, NEXT]))
        start = re.search(r'\{\s*"tool"', said)
        if not start: say(f"{turn:2} {said}"); return said                                   # it asks for nothing: finished
        try:
            call = json.JSONDecoder().raw_decode(said[start.start():])[0]; said = json.dumps(call)
            say(f"{turn:2} {call['tool']} {call.get('file') or call.get('command')}")
            result = do(call, home) if allowed(call) else NO
        except Exception as problem: result = f"That did not work: {problem!r}"
        page.append(f"YOU: {said}\nRESULT: {result}")


if __name__ == "__main__":
    agent(sys.argv[2], Path(sys.argv[1]))
