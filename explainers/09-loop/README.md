# Loop engineering, in five minutes

You don't write a better prompt. You build the circle the AI runs in: a goal, the work, a check, what is good stays, and a stop. This folder is that circle in about 30 lines of Python, and a count of what happens when you take a part out.
From the channel [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages.

## Run it

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/09-loop
python3 loop.py
```

The job: eight headlines for a café's ad, 26 to 30 characters each. `loop.py` is the circle, `job.py` holds the goal and the check. **Change `job.py` and it is your loop.** A check can be anything you can count or compare: the length of a text and the words that must be in it, a sum that has to match, a link that has to open.

`ai.sh` asks a small model through the [Codex](https://github.com/openai/codex) program (you have to be signed in there), with its tools switched off. `EFFORT=high` or `MODEL=…` in front changes it. For Claude Code replace the last lines of `ai.sh` by `exec claude -p`; I ran mine with Codex. Every run counts against your plan.

## The same loop for code

In `code/` the check is a file with 12 tests, and 9 of them fail. Copy the folder somewhere else first, because the AI changes a file in it:

```
cp -r code /tmp/hours && cd /tmp/hours && ./fix.sh
```

The tests decide, not the AI, and after six turns it stops.

## What I counted

gpt-6-luna at low effort, 29 December 2026, at most six turns. Your numbers will differ. `python3 compare.py table` prints this from `runs.jsonl`.

| Way | Every headline right | Turns | Middle time |
| --- | --- | --- | --- |
| one prompt, no loop | 5 of 30 | 1 | 4 s |
| the AI checks its own work | 1 of 20 | 5.8 | 24 s |
| a program checks, the AI only hears "try again" | 9 of 20 | 4.8 | 24 s |
| a program checks and says what is wrong | 15 of 20 | 4.0 | 19 s |
| the same, and good lines are kept (`loop.py`) | 20 of 20 | 2.6 | 10 s |

- With one prompt the AI wrote DONE 11 times. 7 of those 11 were not done.
- Checking its own work it ended with DONE 4 times. 4 of those 4 were not done. 5 times all eight lines were right at some turn, and it did not notice or changed them again.
- Without "keep", repairing one line often broke another, because the AI writes all eight again.

**A hole in my own check.** In two answers the AI had written the count into the headline: `Small Café, Big Flavor (22)`. That is 27 characters, so my check called it good. The check knew nothing about brackets. The line `a number in it` in `job.py` was added after the count. What you don't check, nobody has checked: look at the first results yourself.

## Built into the tools

| Where | What you write | Who decides that it is finished |
| --- | --- | --- |
| Claude Code | `/goal every test in test/auth passes, or stop after 20 turns` | another model, after every turn |
| Claude Code | `/loop 5m check the deploy` | the clock, and you |
| Claude Code, from a script | `claude -p "…" --max-turns 10 --max-budget-usd 1` | your script; the two limits stop it |
| any agent | a loop like `code/fix.sh` | your tests |

## When not to build one

If you cannot say how you would check the result, don't loop. A loop with no check only spends money faster.

## Read more

- [Anthropic: getting started with loops](https://claude.com/blog/getting-started-with-loops) (30 June 2026): the Claude Code team's own definition
- [Claude Code: keep working toward a goal](https://code.claude.com/docs/en/goal) and [run prompts on a schedule](https://code.claude.com/docs/en/scheduled-tasks)
- [Claude Code: every flag](https://code.claude.com/docs/en/cli-reference), with the two limits
- [IBM: loop engineering](https://www.ibm.com/think/topics/loop-engineering) (17 July 2026)
- [Anthropic: building effective agents](https://www.anthropic.com/research/building-effective-agents) (19 December 2024)
