# Agent swarms, in five minutes

One splits the job, a few do a part each on a clean page, and one puts it back together. This folder is that swarm in about 40 lines of Python, and an honest count of when it helps and when it breaks the job.
From the channel [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages.

## Run it

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/10-swarm
python3 swarm.py
```

240 small delivery notes, eight helpers with 30 notes each, three at the same time. Every helper gets the order and its own part, nothing else. At the end plain code compares the answer with the right one. `python3 swarm.py one` gives the whole pile to one AI.

`ai.sh` asks a small model through the [Codex](https://github.com/openai/codex) program (you have to be signed in there), with its tools switched off. `EFFORT=high` or `MODEL=…` in front changes it. For Claude Code replace the last lines of `ai.sh` by `exec claude -p`.

**Your own pile:** write your own order in place of `NOTES`, and give `split` your own list of lines: reviews, mails, page texts.

## What I counted

gpt-6-luna at low effort, ten rounds each. A round is right only when every single order (or the last number) is right. Your numbers will differ. `python3 compare.py table` prints this from `runs.jsonl`.

| Job | Who | Right | Middle time |
| --- | --- | --- | --- |
| 240 notes, which came late? | one AI | 10 of 10 | 71 s |
| 240 notes, which came late? | a swarm of 8 | 9 of 10 | 27 s |
| 64 steps with one number | one AI | 9 of 10 | 11 s |
| 64 steps with one number | a swarm of 8 | 0 of 10 | 17 s |

These are the counts of 30 December 2026. I counted again because the program I called the model through had added its own instructions, and it passed on only the last message of an answer. `ai.py` is a clean call. **In the film** (29 December) the numbers were:

| Job | Who | Right | Middle time |
| --- | --- | --- | --- |
| 240 notes, which came late? | one AI | 10 of 10 | 44 s |
| 240 notes, which came late? | a swarm of 8 | 7 of 10 | 26 s |
| 64 steps with one number | one AI | 5 of 10 | 4 s |
| 64 steps with one number | a swarm of 8 | 0 of 10 | 18 s |

The lesson stays the same: in the second job the swarm fails every time, and one AI with a clean call is right even more often; in the first job the swarm is much faster and makes a mistake now and then.

- The swarm bought time, not brains. In the film's count, in three of its ten rounds a helper marked one or two orders that were not late; it never missed one.
- In the second job every step needs the number from the step before. A helper in the middle cannot know it. In 5 of the ten rounds (four in the film's count) the one who joins gave no number at all.
- When I asked only for the numbers of the late orders, without a line for every note, one AI skipped up to 47 of about 100, and a swarm up to 24. One line for every note made both careful.

## The one question

Could two people do these parts in two separate rooms, without talking?

| Yes: split it | No: one AI, start to finish |
| --- | --- |
| read 50 reviews, find the angry mails | write one story, one plan, one decision |
| check 20 pages of a website | a chain where every step needs the last result |
| search in ten files | two helpers changing the same file |

It costs more, too: every helper reads the order again. Anthropic says its research system with several agents used about 15 times the tokens of a chat.

## Built into the tools

In Claude Code you can write it in a sentence: `Use three subagents, one for each folder, and give me one summary.` Every subagent has its own context window, and only its report comes back.

## Read more

- [Anthropic: how we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) (13 June 2025): when many agents win, and what they cost
- [Cognition: don't build multi-agents](https://cognition.com/blog/dont-build-multi-agents) (12 June 2025): the other side, with the game whose parts don't fit
- [Claude Code: subagents](https://code.claude.com/docs/en/sub-agents)
