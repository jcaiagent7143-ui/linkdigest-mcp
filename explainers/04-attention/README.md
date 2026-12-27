# Tiny Attention: what does "it" mean?

> The lamp is above the speaker. It **flickers**.

Change one word, *flickers* to *crackles*, and "it" is no longer the lamp but the speaker. This is a complete, trained model with one
attention head and 4,660 numbers that does exactly that, and shows you which words it listened to.
It never saw a lamp and a speaker together in its practice notes.

Lesson 4 of [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.10 or newer and PyTorch, nothing else.

## Try it: five steps

```bash
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/04-attention
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install torch
python ask.py "The lamp is above the speaker. It flickers."
```

The longest bar stands next to `lamp`, and the first line says `lamp`: it works.
Then open the page with the dials: `python page.py`, and go to <http://localhost:8080>. No graphics card is needed.

## Things to try on the page

| Do this | What it shows |
| --- | --- |
| click **it**, then the last word | a word sees itself and the words before it, never the words after it (the mask) |
| **Sharpness** at 0 | every word gets the same share |
| **Sharpness** at 2 | the best match takes almost everything |
| choose `lamp`, **Block this word** | the answer jumps to a light that is not even in the note |
| choose `it`, **Block this word** | nothing changes: that is your comparison |
| `The lamp is above the speaker. It is higher.`, then swap the two | same words, other answer: the places are added to the badges |
| **After training → Before training** | equal shares: it has no idea yet who to listen to |

It knows 33 words. Lights: lamp, bulb, sign, light, beacon, spotlight (they flicker, flash, dim). Sounds: speaker, radio, mic, amp, buzzer,
horn (they crackle, hiss, pop). Any other word is named and refused.

## The whole idea in code (`model.py`)

```python
scores = (question[:, None] * badges).sum(-1) / question.size(-1)**0.5   # how well does every badge fit?
scores = scores.scatter(1, blocked[:, None], -torch.inf)                 # hide what is blocked
shares = scores.softmax(-1)                                              # shares, together 100 percent
mix = (shares[:, :, None] * messages).sum(1)                             # listen by share
```

Question, badge and message are what the papers call query, key and value.

## What came out (20 trainings from scratch, 768 new notes each, middle result)

| Model | Short notes | Long notes with extra devices in front |
| --- | ---: | ---: |
| attention | 100.0 | 33.3 |
| every word gets the same share | 76.0 | 28.9 |
| without the place of the words | 86.5 | 38.9 |
| attention, the word with the biggest share blocked | 2.0 | 37.6 |
| attention, another word blocked | 100.0 | 34.0 |
| one simple rule: take the last pair | 100.0 | 100.0 |

On the notes that ask "which one is higher or lower", the model without places falls from 100 to 46.1.
It only practised short notes, so the long ones are new to it in length, places and choice of devices all at once. If your notes always look the same,
use the rule and not a model. `python count.py` repeats all of this, `counts.txt` holds every single run.

## A real job: the repair list

Press **Repair list** and paste:

```text
Hall | The sign is above the radio on stage. The bulb is above the horn by the wall. The lamp is above the speaker. It flickers.
Booth | The radio is above the lamp. It crackles.
Foyer | The sign is above the mic. It dims.
```

The first guess is wrong (`bulb`). Cut the two sentences that do not matter, read again, check every line, confirm, and save the list as a page of its own.

## Train your own

`python train.py` writes its own 7,680 practice notes and trains on the processor of a laptop. Add your own words in `model.py` and train again: that is the real homework.

## Read more

[Attention Is All You Need](https://arxiv.org/abs/1706.03762) (2017) · are the shares an explanation?
[no](https://arxiv.org/abs/1902.10186), [it depends](https://arxiv.org/abs/1908.04626) · [Lost in the Middle](https://arxiv.org/abs/2307.03172) (models of 2023)

Free to use and change (MIT). By [LinkDigest](https://linkdigest.dev/?ref=youtube).
