# Agent skills, from zero

A skill is a folder with a text file in it, and that file tells an AI how to do one job your way. This is the whole mechanism in one file you can read in five minutes: a menu, a choice, and the card opened only when it is needed.
[Watch lesson 7](https://youtu.be/6vcBrx9Fd8c) of [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages.

## Run it

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/07-skills
export AI=./ai.sh
python3 skills.py "Clean up what we said this morning." talk.txt
```

`AI` is any command that reads text and writes an answer. `ai.sh` uses a small model through the [Codex](https://github.com/openai/codex) program (you have to be signed in there). With Ollama it is `export AI="ollama run <a model you have>"`; I have only counted with the first one.

## Write your own

```
skills/
  your-skill/
    SKILL.md
```

```
---
name: your-skill
description: What it does. When to use it, in the words people really say.
---
1. First step.
2. Second step.
```

In this small program every head line has to be one `key: value`. The same folder works in real tools: Claude Code looks in `.claude/skills/`, Codex in `.agents/skills/` (both also in your home folder). The rules of the format: https://agentskills.io/specification

## What I counted

Same small model (gpt-6-luna, low effort), same invented meeting, 28 December 2026. Your numbers will differ.

**Does the card help?** Ten runs each way, every line compared by `check.py`:

| | Minutes completely in our form |
| --- | --- |
| without the skill | 0 of 10 (it cannot know our form) |
| with the skill | 10 of 10 |

**Is the card opened at all?** Twelve skills on the menu, ten ways to ask, three times each. Only the head changed, never the steps:

| Head of the card | First ten questions | Ten new questions |
| --- | --- | --- |
| `doc-helper`: Helps with documents. | 0 of 30 | 1 of 30 |
| `meeting-minutes`: Writes meeting minutes. | 14 of 30 | |
| `meeting-minutes`, name only, nobody has a description | 15 of 30 | |
| `meeting-minutes`: what it does and when to use it | 21 of 30 | 15 of 30 |
| the same with one more sentence, written after reading the misses | | 26 of 30 |

**Counted again on 30 December 2026**, because the program I called the model through had added its own instructions, and it passed on only the last message of an answer. `ai.py` is a clean call. Without the skill 0 of 10, with it 10 of 10. Ten questions, three times each: the card "Helps with documents" was opened 0 times in 30, the card that says what it does and when to use it 23 times in 30 (21 in the film). So nothing changes in what the lesson says.

**In the real Codex** (0.177.4), the card in `.agents/skills/` of a git project, asked in ordinary words: opened in 5 of 5 runs, 4 of the 5 results completely in our form. In a folder that was not a git project it was opened in 1 of 4 runs; I don't know why.

`python3 count.py work 10`, `python3 count.py choose 3` and `python3 count.py new 3` count for your AI; `runs.jsonl` holds my runs of 30 December, `runs-film.jsonl` those in the film.

## Read before you install

A skill from somebody else can bring scripts, and your AI may run them. Open every file first.

## A skill made from a talk

`from-a-talk/SKILL.md` was written by the same small model from what LinkDigest read out of [a recorded talk about skills](https://www.youtube.com/watch?v=CEvIs9y1uog) (AI Engineer, two speakers from Anthropic). An AI cannot watch a video; LinkDigest reads it for the AI: https://linkdigest.dev/?ref=youtube
