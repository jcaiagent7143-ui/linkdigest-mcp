# Five agent patterns, one job: count before you build

One small job, done seven ways: one plain call, the five workflow patterns, and one plain call that may think longer. Sixty letters for every way, and one right answer for every letter, worked out by ordinary code.
From the channel [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages.

The names of the patterns come from Anthropic's article [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (19 December 2024). The shop, the letters, the program and the counting are ours; Anthropic had no part in them.

## Run it

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/13-agent-patterns
python3 result.py                 # what came out, from runs.jsonl (no AI is asked)
python3 job.py 24                 # the rules, the order, letter 24, and its right amount
python3 one.py 24 plain 6         # the same question six times, live
python3 one.py 24 judge           # one pattern at work: plain, think, chain, route, vote, boss, judge
python3 count.py 0 5              # count for yourself: letters 0 to 4, every way
python3 result.py my_runs.jsonl   # what came out of your own count
```

`ai.py` asks a cheap model through the [Codex](https://github.com/openai/codex) program (you have to be signed in there; it counts against your plan), with all of Codex's own tools switched off. For another AI, write your own `ask()` there.

## The job

A customer writes to a small coffee shop that we made up. How much money goes back? Every call begins with the same page: the shop's rules, one order, one letter. (Only the second call of the router sees less, the rules for its kind of letter.) `job.py` makes the letters and works out the right amount.

## The ways

| In `ways.py` | Name in the article | An everyday picture | Take it when |
| --- | --- | --- | --- |
| `plain` | | just asking once | always first |
| `chain` | prompt chaining | cooking from a recipe | the steps are always the same, and you want to look in between |
| `route` | routing | the front desk at the hospital | different kinds of questions need different rules |
| `vote` | parallelization, voting | asking three friends, taking the middle | a mistake is expensive, and they don't all make the same one |
| `boss` | orchestrator-workers | moving house: you the kitchen, you the books | nobody can know the parts before you start |
| `judge` | evaluator-optimizer | a friend reads your email before you send it | you can say clearly what "right" means |
| `think` | (no pattern) | the plain call, effort medium instead of low | the bill says that it did not think |

"Take it when" is advice, close to what the article says. It is not something we counted.

## What came out

gpt-6-luna, 30 December 2026, low effort (the last row: medium). `python3 result.py` prints:

```
                      1-30 31-60  of 60  calls tokens  sec
one plain call          21    20     41    1.0   1.0x   5.2
router                  20    17     37    2.0   1.5x   8.2
vote                    25    21     46    3.0   3.0x   6.1
chain                   26    21     47    3.0   3.8x  16.0
boss + workers          27    25     52    5.7   6.0x  15.2
writer + checker        27    27     54    2.9   3.2x  14.1
plain, medium effort    29    30     59    1.0   1.1x   6.1

Against one plain call, same letters:
router                10 better 14 worse   can be luck (0.541)
vote                  13 better  8 worse   can be luck (0.383)
chain                 16 better 10 worse   can be luck (0.327)
boss + workers        15 better  4 worse   hardly luck (0.019)
writer + checker      16 better  3 worse   hardly luck (0.004)
plain, medium effort  19 better  1 worse   hardly luck (0.000)

The plain call thought 33 times: 33 right. It did not 27 times: 8 right.
Those 27 letters again, effort medium: 27 right.
```

- **tokens**: in and out added up, against the plain call. **sec**: the middle one of 60 rounds, three rounds at a time.
- **luck**: the same letters for both ways; how often a coin would make a gap as big as this (exact sign test). Six comparisons were made, so 0.019 for the boss is a weak yes, and 0.004 for the checker a better one.
- **Thirty letters were too few.** After the first thirty, the vote and the chain stood at 25 and 26 against 21. On thirty new letters they got 21 each, against 20. The second half was announced before it ran, with the same frozen program.
- **The last row came in later.** We added it after a first practice round of five letters and before the count. It then ran on the same sixty letters as all the others. Practice letters are not counted.
- **How we know whether it thought:** the program that asks the model reports the thinking tokens of every answer (`reasoning_output_tokens`; `think` in `runs.jsonl`). Zero means that it did not think.
- **Thinking is no guarantee.** In the count, all 33 plain answers that had thought were right. The one miss of the last row had thought as well, and so had two wrong answers to letter 24 that we saw while trying things out.
- **The opening of the film** (letter 24, asked six times) is a recording outside the count, the first of three: 3 of 6 right. The other two had 1 and 2.
- **59 against 54 can be luck** (6 letters against 1, p 0.125). So: about as good as writer and checker, for a third of the tokens. Not "better".
- **Not counted:** the five patterns with more thinking. They ran at low effort only, and may do better with more.
- One job, one small model. The whole job fits on one page, which is kind to the plain call. When a job is too big for one call, or its parts are not known before, a pattern can earn its price. Count your own.

## The order we would go

1. One plain call.
2. Look at the bill: did it think at all?
3. If not, let it think longer.
4. Still not enough? Add a checker.
5. Only then more than that.

## Put in your own job

Change `make()` and `job()` in `job.py`: `make(i)` gives case number i with its right answer in `due`, `job(c)` the text. Then count at low and at medium effort, on at least sixty cases, and check a result on cases that were not used to find it.

## In `runs.jsonl`

420 rounds, one on each line, with every question and every answer. `{JOB}` stands for the text of `job(make(letter))`, and `{JOB BROKEN}` for the same page with the rules of one kind only.
