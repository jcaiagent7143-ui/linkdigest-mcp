# A small harness, from zero

The program around an AI model, in one file you can read in five minutes: hands (tools), a loop and a check.
The film: [Harness Engineering Explained From Zero](https://youtu.be/WIaTmxK7oeg) (7 minutes), lesson 6 of [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages.

## Run it

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/06-harness
export AI=./ai.sh
python3 harness.py jobs/bills
```

`AI` is any command that reads text and writes an answer. `ai.sh` uses a small model through the [Codex](https://github.com/openai/codex) program (you have to be signed in there). With Ollama it is `export AI="ollama run <a model you have>"`; I have only counted with the first one.

Then:

- `python3 harness.py jobs/bills --no-check` leaves the check out. Read `jobs/bills/files/bills.csv` yourself.
- `python3 page.py` shows every step in the browser, with every bill marked right or wrong. `python3 page.py kept/check.json` replays four of my runs without any AI.
- `python3 harness.py jobs/chapters` writes the chapters for a video from its subtitles.

## Your own job

A job is a folder with three things:

| | |
| --- | --- |
| `task.md` | what you want, in plain words |
| `check.py` | what must be true of the result. It prints what is wrong; it prints nothing when it finds nothing |
| `files/` | the only place the AI's hands can reach |

When a wrong result gets past your check, add the line that would have caught it. That habit is the engineering part.

## What I counted

Ten runs each way, every table compared with the right one afterwards:

| How the AI worked | Tables completely right |
| --- | --- |
| Asked in a chat, without the bills | 0 of 10 (it cannot open files) |
| All 25 files pasted into the chat | 1 of 10 |
| Hands and loop (`--no-check`) | 6 of 10; one run wrote no table and still said it was done |
| Hands, loop and check | 10 of 10, in 4 to 11 steps |

**Counted again on 30 December 2026**, because the program I called the model through had added its own instructions, and it passed on only the last message of an answer. `ai.py` is a clean call. Pasted into the chat 1 of 10, hands and loop 6 of 10, hands, loop and check 10 of 10: the same numbers.

An earlier version of `check.py` let a wrong day pass, and later a wrong amount on the bill without a printed sum. Both rules were added before these ten runs.

Same model (gpt-6-luna, low effort), same 25 bills, 28 December 2026. Your numbers will differ. `python3 count.py 10` counts for your AI; `runs.jsonl` holds the runs of 30 December, `runs-film.jsonl` those in the film.

## Limits

- The check finds only what somebody thought of. A run that passes can still be wrong.
- `check.py` is run as a program on your computer: use only checks you have read.
- The bills are invented by `make_bills.py`.

LinkDigest gives an AI one more pair of hands: a link to a video or post goes in, the text comes out. https://linkdigest.dev/?ref=youtube
