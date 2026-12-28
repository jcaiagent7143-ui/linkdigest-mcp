"""A small harness: the program around an AI model. It gives the model tools, a loop and a check.

    AI="ollama run qwen3" python harness.py jobs/bills

AI is any command that reads text and writes an answer. No packages needed.
"""
import json, os, re, subprocess, sys
from pathlib import Path

RULES = """You are the head of a program and the program is your hands. You write one JSON object, the program does it
and shows you what came out; then you write the next one. Nothing but JSON. This is all it can do:
{"tool": "list"}                                  names of the files
{"tool": "read", "files": ["a.txt", "b.txt"]}     what stands in them
{"tool": "write", "file": "x.csv", "text": "..."} make a file
{"tool": "done"}                                  the job is finished
"""


def ask(text):
    """The model: text in, text out. It is the only line that knows which AI you use."""
    got = subprocess.run(os.environ.get("AI", "ollama run qwen3"), shell=True, input=text, capture_output=True, text=True)
    if not got.stdout.strip():
        sys.exit("The AI gave no answer. Try your AI command by hand first. " + got.stderr[-300:])
    return got.stdout


def use(call, folder):
    """The hands: do what the model asked for, and only inside this one folder."""
    inside = lambda name: folder / Path(name).name
    if call["tool"] == "list":
        return "\n".join(sorted(p.name for p in folder.iterdir()))
    if call["tool"] == "read":
        return "\n\n".join(f"--- {name}\n{inside(name).read_text()}" for name in call["files"])
    if call["tool"] == "write":
        inside(call["file"]).write_text(call["text"])
        return "written"
    return "there is no such tool"


def check(job):
    """The inspector: ordinary code, no AI. Empty means nothing wrong was found."""
    return subprocess.run([sys.executable, job / "check.py", job / "files"], capture_output=True, text=True).stdout.strip()


def run(job, checked=True, steps=15, say=print):
    notes = [RULES, "THE JOB\n" + (job / "task.md").read_text()]
    for step in range(1, steps + 1):
        answer = ask("\n\n".join(notes))
        try:
            call = json.loads(re.search(r"\{.*\}", answer, re.S).group(0))
            say(f"{step:2}  AI asks: {call['tool']} {call.get('file') or ' '.join(call.get('files', []))[:60]}")
            if call["tool"] == "done":
                wrong = check(job) if checked else ""
                if not wrong:
                    say("    finished" + (", the check found nothing wrong" if checked else ", because the AI says so"))
                    return step
                say("    check: " + wrong.replace("\n", "\n           "))
                result = "Not finished. The check found:\n" + wrong
            else:
                result = use(call, job / "files")
        except Exception as problem:
            result = f"That did not work: {problem!r}"
            say("    " + result)
        notes.append(f"YOU ASKED\n{answer.strip()}\n\nTHE PROGRAM ANSWERS\n{result}")
    say("    stopped: too many steps")


if __name__ == "__main__":
    run(Path(sys.argv[1]), checked="--no-check" not in sys.argv)
