# Can a crossing light teach a useful description?

Run `python lights.py` from this directory with Python 3.9+ and NumPy. No downloads, training files or graphics card are needed. The program prints each seed, the comparison for each flicker level, and the dials, predictions and exam marks for the selected ordinary run. The frozen outputs in the film use NumPy 2.5.4. For the complete numerical evidence, see the adjacent results.csv.

## The small world

Each row contains 16 readings. The leading pair is (+1, −1) for left or (−1, +1) for right. It switches in the next row. The other 14 readings get independent random signs. Their magnitude is 0, 1 or 2. Each seed supplies 128 balanced practice pairs. We start each method at the same encoder settings and reuse the same data, labels, step size and 200 updates. Each update sees all pairs. The only labels used for decisions come from one new reference per side. A separate balanced set of 100 rows measures accuracy. At the quiet level these are new draws of just two possible rows.

A row times a column of dials gives a single number. With the settings frozen, round to hundredths and use the side of the nearest reference. Ties take the top reference. The program also measures the unrounded result. A constant description always scores 50 on this balanced exam.

## What changes

- **guard** predicts one number from another. Only the guessing side receives an error update. The target uses a copy that retains 90% of its settings each turn. Rescaling the encoder to unit length prevents all its dials going to zero. It cannot guarantee useful descriptions.
- **dots** predicts all 16 next readings. Its encoder uses the same rescaling. Its output needs 16 dials versus one for guard, so total parameter counts differ. The film shows on and off by the sign of each guess. Training uses continuous errors.
- **bare** predicts a number with a shared encoder on both sides. Both paths carry an error update and the dials can shrink. Changing these protections together cannot isolate their separate effects.

Training minimizes half the squared distance summed over outputs and averaged over pairs. The logged error is mean squared error per output. Compare methods on the common exam because prediction targets have different units. The trace samples that exam for diagnostics every five steps. Its marks never set an update, stopping point or reference. Spread is the population standard deviation of unrounded descriptions on the exam. A tiny spread warns of trouble at fixed precision. Small numbers alone do not prove all information has vanished.

## Copy the guarded update

Use equal-shaped arrays of consecutive readings. Each row is one observation. Align columns and choose a consistent scale from practice data only. The following is the core in lights.py with names kept short so it fits on screen.

```python
import numpy as np

def train_pairs(x, y, seed=0, turns=200, rate=.08, memory=.9):
    unit = lambda v: v / np.linalg.norm(v)
    w = unit(np.random.default_rng(seed).normal(size=x.shape[1]))
    slow, head = w.copy(), np.zeros(1)
    for _ in range(turns):
        z = x @ w
        guess = z[:, None] * head
        target = (y @ slow)[:, None]
        diff = guess - target
        dw = x.T @ (diff @ head) / len(x)
        head -= rate * (z @ diff) / len(x)
        w = unit(w - rate * dw)
        slow = memory * slow + (1 - memory) * w
    return w
```

For a packing table, keep a complete shift aside. Try a fixed camera strip with one brightness reading per column. Establish a simple rule that times how long the front edge stays still. Then try the code above on consecutive strips from other shifts. Freeze the returned column of dials. With `z = strips @ w`, monitor `z.std()` across varied examples. Try `abs(np.diff(z))` as a movement signal. Use marked practice stops to choose a threshold and minimum duration. A weak signal may mean you need more than a single number. Change tape while keeping motion fixed, then change motion with the same tape. Count missed stops and false alarms separately on the held shift for both methods. Keep the simple rule if it works. Use a fresh shift for any subsequent comparison.
