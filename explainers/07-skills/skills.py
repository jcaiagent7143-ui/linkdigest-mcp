"""Agent skills in one small file: a menu, a choice, and the whole card only when it is needed.

    export AI=./ai.sh
    python3 skills.py "Clean up what we said this morning." talk.txt

AI is any command that reads text and writes an answer. No packages needed.
"""
import os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent


def ask(text):
    """The model: text in, text out."""
    got = subprocess.run(os.environ.get("AI", "ollama run qwen3"), shell=True, input=text, capture_output=True, text=True)
    if not got.stdout.strip():
        sys.exit("The AI gave no answer. Try your AI command by hand first. " + got.stderr[-300:])
    return got.stdout.strip()


def cards(folder=HERE / "skills"):
    """A skill is a folder with one text file, SKILL.md: name and description on top, the steps below."""
    found = {}
    for file in sorted(folder.glob("*/SKILL.md")):
        head, steps = re.match(r"---\n(.*?)\n---\n(.*)", file.read_text(), re.S).groups()
        card = dict(line.split(": ", 1) for line in head.splitlines())
        found[card["name"]] = {**card, "steps": steps.strip()}
    return found


def menu(skills):
    """All the AI sees at the start: one line for each skill."""
    return "\n".join(f"- {card['name']}: {card['description']}" for card in skills.values())


def choose(request, skills):
    """The AI reads the menu and names the card it wants. Nobody else decides."""
    answer = ask(f"Before you start you may open one of these skills:\n{menu(skills)}\n\nTHE REQUEST\n{request}\n\n"
                 "Which one do you open? Answer with its name only, or with: none")
    return next((name for name in skills if re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", answer)), None)


def work(request, text, skills):
    name = choose(request, skills) if skills else None
    steps = f"\n\nFOLLOW THESE STEPS\n{skills[name]['steps']}" if name else ""
    return name, ask(f"{request}{steps}\n\nTHE TEXT\n{text}\n\nAnswer with the finished text only.")


if __name__ == "__main__":
    skills = cards()
    print(f"menu: {len(skills)} skills, {len(menu(skills))} letters")
    name, result = work(sys.argv[1], Path(sys.argv[2]).read_text(), skills)
    print(f"opened: {name} ({len(skills[name]['steps'])} letters)\n" if name else "opened: none\n")
    print(result)
