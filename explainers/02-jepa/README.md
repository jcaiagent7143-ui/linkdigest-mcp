# 02 JEPA

JEPA is a way of learning: hide a part, and guess a **description** of the hidden part instead of the part itself. The machine writes the descriptions too, so it needs a guard against writing the same one for everything (a collapse).

## `program/`: the experiment from the video

Two flashing crossing lights, and 14 other readings that only flicker. One program guesses every light, one guesses a single-number description, and one does the same with its guards taken off. Python and NumPy, a few seconds:

```bash
cd program
pip install numpy
python lights.py
```

31 runs for each amount of flicker, and an exam of 100 new pictures after each:

| Flicker | Descriptions do better | Guessing every light does better | Equal |
| --- | --- | --- | --- |
| off | 0 | 0 | 31 |
| ordinary | 0 | 10 | 21 |
| double | 2 | 15 | 14 |

Without its guards the program looks almost perfect in practice and always gets 50 of 100 in the exam, like tossing a coin. And for something as small and tidy as this, guessing every light is the better choice. Descriptions start to pay with big, messy pictures and video: see the [I-JEPA](https://arxiv.org/abs/2301.08243) and [V-JEPA 2](https://arxiv.org/abs/2506.09985) papers.

`program/README.md` explains each line and how to try the idea on your own recordings.
