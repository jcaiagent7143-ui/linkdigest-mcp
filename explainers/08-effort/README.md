# Reasoning effort, from zero

Effort is how much scratch paper an AI may use before it has to answer. This folder asks one small model the same question again and again, changes only that one word, and lets plain Python check the answers.
The lesson: [Reasoning Effort Explained From Zero](https://youtu.be/I305d3g9li4), six and a half minutes, on [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages.

## Try it with your own question

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/08-effort
python3 count.py mine 10
```

Open `tasks.py` and change `mine`: your question, and one line that says how you would know the answer is right.

```python
def mine(i):
    ask = "What is 17 times 24? Answer with one number."
    return ask, lambda answer: "408" in answer
```

`ai.sh` asks a small model through the [Codex](https://github.com/openai/codex) program (you have to be signed in there) with its tools switched off. `MODEL=… python3 count.py mine 10` asks another one. Every run counts against your plan.

## The word itself

| Where | What you write |
| --- | --- |
| Codex | `codex -c model_reasoning_effort="high"` |
| OpenAI API | `"reasoning": {"effort": "high"}` |
| Claude API | `"output_config": {"effort": "high"}` |

Which levels exist depends on the model. OpenAI describes effort as something that guides the model, Anthropic as a signal and not a strict budget. Thinking is billed like the text you read.

## What I counted

**Correction, 30 December 2026.** In the film I say that on medium this AI does not think at all. That is wrong, and the mistake was mine: the program I called the model through had added its own instructions. With a clean call (`ai.py`, now in this folder) medium thought in all 30 runs and was right in 5 of them. High is where it was: 16 of 30, in the film 15 of 30. And with the checking program behind it, medium got every round right too.

gpt-6-luna. Your numbers will differ. `python3 count.py table` prints the clean counts from `runs.jsonl`; the runs in the film are in `runs-film.jsonl`.

**A café's rota with nine rules** (`rota.py`). 14,012 of 1,280,000,000 possible rotas keep every rule; `python3 rota.py` counts them in half a minute.

| Effort | Every rule kept, clean call (30 December) | Middle time | Tokens of thinking | In the film (29 December) | Thinking in the film |
| --- | --- | --- | --- | --- | --- |
| none | 0 of 10 | 4 s | 0 | 0 of 15 | 0 |
| low | 0 of 10 | 4 s | 0 in 8 of 10, about 450 in the other two | 0 of 15 | 0 |
| medium | 5 of 30 | 18 s | about 700, thought in 30 of 30 | 0 of 15 | 0, in all 15 |
| high | 16 of 30 | 23 s | about 1,000, thought in 30 of 30 | 15 of 30 | about 1,000 |

In the film's count the first five runs at high were all right, and then only two of the next ten. Five runs are not a test.

**The same question, but a program names the broken rules and the model tries again** (`loop.py`, at most eight tries):

| Effort | Ended with every rule kept, clean call | In the film |
| --- | --- | --- |
| none | not counted again | 0 of 8 rounds |
| medium | 10 of 10, 4 at the first try, none after more than 7 | 4 of 10 |
| high | 10 of 10, 5 at the first try, none after more than 5 | 10 of 10 |

So more effort helps on this job, and a check helps more. What follows is from 29 December and was not counted again.

**An easy job** (phone number, quantity and time out of a short message): right 9 of 9 at every level, always in under five seconds. High barely thinks here either.

**Small tries, too few to prove anything:** "write your working first" helped the rota once in four at medium and never at none. Three questions with numbers that don't matter were answered right at every level. Asked how many rotas keep every rule, the model was wrong at none and at high.

## Read more

- [OpenAI: reasoning models](https://developers.openai.com/api/docs/guides/reasoning)
- [Anthropic: effort](https://platform.claude.com/docs/en/build-with-claude/effort)
- [Inverse Scaling in Test-Time Compute](https://arxiv.org/abs/2507.14417) (2025): tasks where longer reasoning makes answers worse
- [Chain-of-Thought Prompting](https://arxiv.org/abs/2201.11903) (2022): working written out helps large models
- [Scaling LLM Test-Time Compute Optimally](https://arxiv.org/abs/2408.03314) (2024): how much thinking pays off depends on the question
