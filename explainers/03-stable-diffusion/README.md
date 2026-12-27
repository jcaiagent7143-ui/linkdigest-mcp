# Tiny Stable Diffusion

A complete text-to-picture model that is small enough to train on a laptop: 7 million numbers instead of about a billion.
It paints one object on a floor, 64 × 64 dots, from two words: a colour and a shape.
It has the same four parts as the big one: a **squeezer** (picture → small code and back), **noise**, a **guesser** that looks at your
words at every step, and **guidance**, the dial for how strongly the words pull.

Lesson 3 of [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.10 or newer and PyTorch, nothing else.

## Try it: five steps

```bash
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/03-stable-diffusion
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install torch
python paint.py "red ball"
```

The last line writes `red-ball.png` and `red-ball-steps.png`, where you see the ball come out of the noise, from left to right. If you see a red ball, it works.
`pip install torch` loads about 140 MB on a Mac, 130 MB on Windows and 540 MB on Linux.
No graphics card is needed: a picture takes under a second on the processor of a recent laptop, plus a few seconds to start.

Then open the page with the dials: `python page.py`, and go to <http://localhost:8080>.

## Things to try

| Command | What it shows |
| --- | --- |
| `python paint.py "red ball" --guidance 0` | the words are ignored: the same picture, whatever you ask for |
| `python paint.py "red ball" --guidance 15` | pulled too hard: the picture burns |
| `python paint.py "green cube" --steps 1` | one big guess is a blur; many small ones are a picture |
| `python paint.py "red ball" --seed 2` | other noise, other picture; the same seed is always the same picture |
| `python paint.py "purple ring"` | never shown in training, no purple ring and no green cone was: it puts the two ideas together |
| `python paint.py "red car"` | a word it never learned: it says so, and paints something red |

## Start from a picture you already have

```bash
python paint.py "red ring" --seed 4
python repaint.py red-ring.png "blue ring" --change 75
```

The ring turns blue; its place, its size and its shadow stay. `--change` says how far the picture goes into the noise: too little and the ring
stays red, too much and it is another photo. Stable Diffusion has the same dial, called strength.
On the page, press **Draw** and make a rough sketch with the mouse, or press **Keep** to go on from the last picture.
Any ordinary `.png` works; it is made 64 × 64 dots small first.

Colours: red, green, blue, yellow, purple, white. Shapes: ball, cube, cone, ring.

## Train your own

`python train.py` draws its own 12,000 training pictures (`pictures.py`), so there is nothing to download and nobody's work is copied.
It took 69 minutes on a MacBook with an M4 chip. Add your own shape in `pictures.py` and train again: that is the real homework.
`python count.py` measures how often the picture is what the words said.

## The files

| File | Lines that matter |
| --- | --- |
| `model.py` | `add_noise` (one line), `Squeezer`, `Guesser`, `paint` (the whole loop, about 15 lines) |
| `train.py` | part 1 teaches the squeezer, part 2 shows the guesser noise and asks it which noise was added |
| `paint.py`, `repaint.py`, `page.py` | use it |

Free to use and change (MIT). By [LinkDigest](https://linkdigest.dev/?ref=youtube).
