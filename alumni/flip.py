import numpy as np
import pandas as pd
from engine import play
from model import main, scale, strengths
from seasons import GA
from tactics import K, mix, pair

rows = []
for o in [-0.6, -0.3, 0, 0.3, 0.6]:
    for q in [-0.42, 0, 0.42]:
        v = main.copy()
        v[[0, 2], 3] += [o / 2, -o / 2]
        v[[0, 2], 0] += [q / 2, -q / 2]
        z = strengths(v, mix)
        x = pair(z[0], z[2], GA[0], GA[2], scale(mix), K[0], K[2])
        y = play(np.tile(x, (24000, 1)), 8134)
        rows.append([o, q, (np.sign(y[:, 0] - y[:, 1]).mean() + 1) / 2])
f = pd.DataFrame(rows, columns=["OL_shift", "QB_shift", "Alabama"])
f.to_csv("flip.csv", index=False)
print(f)
