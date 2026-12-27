# 01 Recursive self-improvement

Three small programs, Python standard library only.

## `improver.py`: one line of difference

You are in fog, 850 metres from the lowest point of a valley, and you can only feel whether a step went down. Every round has 30 tries and keeps the best 5.

- **fixed**: every step is about one metre long, for ever
- **recursive**: `s *= math.exp(rng.gauss(0, 0.7))` changes the step length too, and one test decides about both

| Median distance over 101 runs | fixed | recursive |
| --- | --- | --- |
| round 10 | 842 m | 117 m |
| round 20 | 828 m | 0.76 m |
| round 40 | 802 m | 0.06 mm |

**How strongly should the improver change?** Change `0.7` in that line. Median distance after 40 rounds, 101 runs each:

| 0 | 0.1 | 0.2 | 0.4 | 0.7 | 1 | 2 | 3 | 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 801 m | 685 m | 8.5 m | 17 mm | 0.06 mm | 0.01 mm | 0.05 mm | 0.8 mm | 20 mm |

**When the judge has a bug** (far in the east it reports any depth you like), after 100 rounds:

| 101 runs | cheated | reached the goal |
| --- | --- | --- |
| fixed | 0 | 0 |
| recursive | 28 | 73 |
| recursive, with a second judge every 10 rounds | 0 | 101 |

**When the judge is noisy** (off by about 1 m), the recursive search gets stuck at about 20 cm. With the average of 100 judgements it gets to about 2 cm: `run(True, judge=noisy(rng, .1))`.

## `train.py`: the same trick on a neural network

Eight small networks learn to tell two spirals apart. With a learning rate of 0.001, which is far too small, they get 56% right after 1,500 steps. When every 25 steps the two worst copy the two best, weights and learning rate, and then double or halve the rate, they get 100%. Over 24 random starts at that rate: 0 of 24 solved against 24 of 24. This is Population Based Training in its smallest form ([paper](https://arxiv.org/abs/1711.09846), [Ray Tune class](https://docs.ray.io/en/latest/tune/api/doc/ray.tune.schedulers.PopulationBasedTraining.html)).

```python
import train
train.train(True, seed=1, rates=[.001] * 8)
```

## `loop.py`: the loop for your own agent

Plug in `propose`, `works`, the test `stages` and an `outside` judge. Parents are chosen as in the Darwin Gödel Machine: good score, few children, everybody keeps a chance. The demo starts with an empty agent and lets it find its own steps for cleaning up messy prices: from 31% to 98% on tasks it never saw (median of 21 runs, 79% to 100%).

## Limits

These are toys. The improver is one number, and the rule that changes it (`0.7`) never improves. The method behind `improver.py` is step-size self-adaptation from evolution strategies.

## Sources used in the episode

- Darwin Gödel Machine: https://arxiv.org/abs/2505.22954 and https://sakana.ai/dgm/
- Population Based Training: https://arxiv.org/abs/1711.09846
- 什么是 RSI｜AI 自我进化？, Astro_YuYang on Bilibili: https://www.bilibili.com/video/BV1HLWT6UEuc/
