# GPT-6 Luna: 60 refunds, one setting

The small GPT-6 works out refunds for a little shop, sixty letters, at two settings: 41 right on low, 59 on medium. Low wrote every wrong answer without thinking first. And a small exam for your own work: ten questions, one command.
The film: [GPT-6 Luna Test: 60 Refunds, One Setting, 41 to 59 Right](https://youtu.be/8xlcTskOio8), 8 minutes, from the channel [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages. Looking at our answers needs no AI and no account.

**The shop, the letters and the emails are made up.** One model, two days, one run for each letter and setting. It says nothing about writing or code.

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/16-luna-test
python3 look.py 34          # one letter and both answers
python3 look.py wrong       # the 19 that low got wrong, with the tokens it thought
python3 look.py dates       # "within 14 days", and it was 31
python3 look.py thought     # low again: with a thought, and without one
python3 look.py money       # what the shop pays, and what the answers cost
python3 look.py repair      # a second AI that checks, or the setting
python3 look.py sort        # only sorting the same letters, on low
python3 exam.py             # our ten emails, the answers we got
```

## What came out

| | right | tokens of thinking | paid too much | sixty answers cost |
| --- | --- | --- | --- | --- |
| low | 41 of 60 | none for 27 letters | 616.31 | 0.67 cents |
| medium | 59 of 60 | some for every letter | 0.00 | 0.82 cents |

- **All or nothing.** On low it thought about 33 letters and got 33 right. It answered the other 27 at once and got 8 right. On medium those 27 were all right.
- **Sorting can stay on low.** Which kind of letter is it, broken, wrong thing, changed my mind, too late? 60 of 60, and no answer was longer than 6 tokens.
- **A second AI that checks the first** got 54 of 60, both on low, for 3.2 times the tokens.
- **Medium still got one wrong**, letter 20, and it had thought about it. Somebody should look before money goes out.

The costs are OpenAI's list prices of 1 January 2027 ($0.10 for a million tokens in, $0.50 out). We asked through Codex on a ChatGPT plan, so nobody sent us a bill for them. The amounts in the letters have no currency; the film says dollars.

## Your own exam

```
python3 exam.py mine.txt new
```

This asks live, two calls for every question, through the [Codex](https://developers.openai.com/codex/) command line you are signed in to. It uses up a little of your plan. Without `new` it only shows answers it already has.

`mine.txt` is the task, a line with `===`, and then your questions, each with its right answer behind `= ` and `---` in between. [cases.txt](cases.txt) is ours:

```
Today is Monday, 4 January 2027. Read the emails. When do we meet, in my time?
Write only the answer on the last line, like this: 6 January 14:30
===
Tom: Thursday, 14:00, works for me.
Me: Could we do it an hour earlier?
Tom: I eat then. Let's leave it as it was.
= 7 January 14:00
---
...
```

- **Take an example that can't be an answer.** Ours is a mistake we left in: "6 January 14:30" is by accident the wrong answer to email 9, and low answered exactly that. Did it copy the example, or did it get lost? Nobody can tell any more. Write "31 February 25:00" instead.
- **Ten questions can throw a setting out. They can't prove it.** Something that is wrong every fifth time still gets ten out of ten about once in ten exams (0.8 to the power of 10 is 11%).
- The answer has to be one short line, because the program compares it letter by letter.

On our ten emails low got 8 right and medium 10. Somebody who saw only the emails worked out the ten answers again and got the same ones.

## The setting

In a request to OpenAI it is `"reasoning": {"effort": "medium"}`. For GPT-6 Luna medium is where it stands if you say nothing. That isn't so for every model: on 1 January 2027 Codex started GPT-6 Luna at medium and GPT-6.3-Astra at low (we have not tested that one). To see your own list:

```
codex debug models | python3 levels.py
```

Every answer comes with a count of its tokens. The line to look at is `reasoning_output_tokens` in Codex, `output_tokens_details.reasoning_tokens` in the API.

## Where things come from

- The sixty letters, the shop's rules and all recorded answers: [../13-agent-patterns](../13-agent-patterns/) (`job.py`, `runs.jsonl`)
- GPT-6 Luna, prices and levels: <https://developers.openai.com/api/docs/models/gpt-6-luna>
- OpenAI on low, medium and high: <https://developers.openai.com/api/docs/guides/reasoning>

OpenAI had no part in this.
