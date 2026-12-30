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

**Correction, 30 December 2026.** In the film, one prompt was right 5 times in 30, and the AI checking its own work 1 time in 20. Both numbers are far too low, and the mistakes were mine:

1. The program I called the model through had added its own instructions, and it passed on only the last message of an answer. `ai.py`, now in this folder, is a clean call.
2. My single prompt was not the prompt the loop gets. It had one more line, "When every rule is kept, write DONE". That line alone made the answers much worse, see below. For a few hours this page said "16 of 30" for that prompt.

gpt-6-luna at low effort, at most six turns. Your numbers will differ. The fair comparison, everybody starts from the same prompt:

| Way | In `compare.py` | Every headline right, clean call (30 December) |
| --- | --- | --- |
| one prompt, no loop | `plain` | 25 of 30 |
| the AI checks its own work, up to six turns | `itself2` | 22 of 30 |
| a program checks, the AI only hears "try again" | `again` | 19 of 20 |
| a program checks and says what is wrong | `told` | 19 of 20 |
| the same, and good lines are kept (`loop.py`) | `keep` | 29 of 30 |

What these counts show:

- **Its own check did not help.** In the 30 rounds of `itself2` the first answer was right 24 times. It then repaired 4 of the 6 wrong ones and broke 6 of the 24 right ones. 22 times it ended with DONE, and 3 of those 22 were not done.
- **A program that counts repairs and breaks nothing.** In the 30 rounds of `loop.py` the first answer was right 27 times. Two of the other three were repaired in the second turn. In one round the AI missed the length five times in a row, and the loop stopped and said so.
- **On this small job one prompt is right most of the time.** 25 against 29 of 30 can be luck. What the loop adds for certain: you know which answers are done.
- "Try again", saying what is wrong, and keeping good lines came out alike here. These counts do not show that you need all three.

**One more line, and the answers got worse.** The same prompt, 30 times each, in turn:

| The prompt | Way | Right | Answers that took under 8 seconds |
| --- | --- | --- | --- |
| as in `job.py` | `plain` | 25 of 30 | 2 |
| and: when every rule is kept, write DONE on a last line | `once` | 12 of 30 (28 of 60 with the rounds before) | 18 |
| and: then write END on a last line | `end` | 10 of 30 | 23 |

The quick answers were nearly all wrong (5 of 43 right), the slow ones nearly all right (42 of 47). It looks as if the model thinks less often when the prompt ends with a small order about the form. I saw this with one model, at low effort, on one job. It is a reason to count your own prompt again after every small change, not a law.

**In the film** (29 December, not a clean call): one prompt with the extra line 5 of 30, the AI's own check 1 of 20, "try again" 9 of 20, saying what is wrong 15 of 20, `loop.py` 20 of 20.

`python3 compare.py table` prints the clean counts from `runs.jsonl` (all ways, also the old `itself` with the extra line in its first prompt), `python3 compare.py table runs-film.jsonl` the ones in the film. Every answer is in there, the bad ones too.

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
