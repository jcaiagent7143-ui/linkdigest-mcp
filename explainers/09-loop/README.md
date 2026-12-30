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

`ai.sh` calls `ai.py`, and that asks a small model through the [Codex](https://github.com/openai/codex) program (you have to be signed in there), with Codex's own tools and instructions taken away. `EFFORT=high` or `MODEL=…` in front changes it. For Claude Code replace the last line of `ai.sh` by `exec claude -p`; I ran mine with Codex. Every run counts against your plan.

## The same loop for code

In `code/` the check is a file with 12 tests, and 9 of them fail. Copy the folder somewhere else first, because the AI changes a file in it:

```
cp -r code /tmp/hours && cd /tmp/hours && ./fix.sh
```

The tests decide, not the AI, and after six turns it stops.

## What I counted

**Correction, 30 December 2026.** In the film, the single prompt was right 5 times in 30. That number is too low, and the mistake was mine: the program I called the model through had added its own instructions, and it passed on only the last message of an answer. With a clean call (`ai.py`, now in this folder) the single prompt was right 16 times in 30, and the loop 10 times in 10. So the loop still wins, but by less than the film says.

gpt-6-luna at low effort, at most six turns. Your numbers will differ.

| Way | Every headline right, clean call (30 December) | In the film (29 December) |
| --- | --- | --- |
| one prompt, no loop | 16 of 30 | 5 of 30 |
| the AI checks its own work | 12 of 20 | 1 of 20 |
| a program checks, the AI only hears "try again" | 19 of 20 | 9 of 20 |
| a program checks and says what is wrong | 19 of 20 | 15 of 20 |
| the same, and good lines are kept (`loop.py`) | 10 of 10 | 20 of 20 |

`python3 compare.py table` prints the clean counts from `runs.jsonl`, `python3 compare.py table runs-film.jsonl` the ones in the film. Every answer is in there, the bad ones too.

What stays the same with the clean call:

- **The AI cannot tell you that it is done.** With one prompt it wrote DONE 27 times, and 11 of those 27 were not done. Checking its own work it ended with DONE 12 times, and 6 of those 12 were not done. In 5 of its 20 rounds all eight lines had been right at some turn, and it changed them again.
- **A check outside the AI makes the difference:** 48 of 50 rounds with a program that counts, 28 of 50 without.

What does not:

- In the film, saying what is wrong and keeping good lines each helped a lot. With the clean call "try again" alone gets 19 of 20 on this small job. The two parts did not hurt, but these counts no longer show that you need them.

**A hole in my own check.** In two answers of the first day the AI had written the count into the headline: `Small Café, Big Flavor (22)`. That is 27 characters, so my check called it good. The check knew nothing about brackets. The line `a number in it` in `job.py` was added after that; the counts of 30 December were made with it. What you don't check, nobody has checked: look at the first results yourself.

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
