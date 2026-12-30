# Computer use agents, in five minutes

Look at the screen, choose one action, do it, look again. This folder is that loop in about 40 lines of Python, on a small café page, and an honest count of three ways to do the same job.
From the channel [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer.

## Run it

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/11-computer-use
pip install playwright && playwright install chromium
SHOW=1 python3 use.py eyes
```

A browser window opens and you can watch it book a table. The café runs on your own computer, nothing is really booked.

- `python3 use.py eyes`: the model gets a picture of the page and answers with a click, `x` and `y`
- `python3 use.py labels`: no picture; it gets the list of buttons and boxes, and answers with a number
- `python3 use.py door`: no page at all; it writes one request to the café's address (its API)
- `python3 use.py eyes 7`: another page and another order. Add `check` and code reads the page before it believes "done".

`ai.sh` asks a cheap model through the [Codex](https://github.com/openai/codex) program (you have to be signed in there), with its own tools switched off. `EFFORT=high` or `MODEL=…` in front changes it.

## What I counted

gpt-6-luna at low effort, 30 December 2026, ten orders for each way, the same ten every time. A round is right only when the café's own book holds exactly the table that was ordered. `python3 compare.py table` prints this from `runs.jsonl`:

```
eyes         looks  8   49 s    6 right, 2 booked something wrong, 2 said done, nothing booked
eyes+check   looks  8   43 s    5 right, 5 booked something wrong
labels       looks  8   39 s    9 right, 1 booked something wrong
labels+check looks  8   51 s    9 right, 1 never got there
door         looks  1    3 s    10 right
```

- gpt-6-luna is a cheap model, and [OpenAI's own guide](https://developers.openai.com/api/docs/guides/model-selection) ranks it last of its four for computer use. It got a plain picture and answered with two numbers, without OpenAI's computer use tool. A better model should aim better: read the lines against each other, not as a grade for all agents.
- With eyes, every wrong table came from a click that landed on another button than the one the model named: it aimed at Tuesday and hit Wednesday. The page showed the wrong day in blue, and the model did not notice.
- `check` only asks whether the page says "Booked". It ended the empty "done", and it did not find one wrong table. Compare the result with the order, not with the word "done".

## Which way when

| What there is | Take |
| --- | --- |
| an API, an MCP server, a file to download | the door |
| a normal web page | labels: the browser already keeps that list for screen readers |
| only a picture: an old program, a remote desktop, a game | eyes |

And before you let it loose: a stop after so many looks (`MOST` in `use.py`), code that compares the result with the order, and a person's yes before it pays, sends or deletes. A page can also give orders to your agent, because the model reads every word on it. Give it no more than the job needs.

## Read more

- [Anthropic: the computer use tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool), with a sample loop and what to watch out for
- [OpenAI: Skydive](https://openai.com/index/meet-skydive/) (14 December 2026)
- [NVIDIA: NOCA](https://github.com/NVIDIA/NOCA) and [its paper](https://arxiv.org/abs/2612.29645): the model proposes, code outside the model decides
- [OSWorld](https://osworld-v1.xlang.ai/): 369 real tasks on a real desktop, checked by a script
