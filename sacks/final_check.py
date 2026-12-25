import numpy as np
import pandas as pd

r = pd.read_csv("sim.csv")
null = pd.read_csv("null.csv")
assert len(null) == 3000 and len(r) == 4800
assert not set(null.rep) & set(r.rep)
out = []
for m, d in r.groupby("scale"):
    cutoff = null[null.scale == m].estimate.abs().quantile(0.95)
    for effect, t in d.groupby("effect"):
        p = (t.estimate.abs() > cutoff).mean()
        n = len(t)
        q = 1.96**2
        mid = (p + q / (2 * n)) / (1 + q / n)
        w = 1.96 * np.sqrt(p * (1 - p) / n + q / (4 * n * n)) / (1 + q / n)
        out.append([m, cutoff, effect, n, p, mid - w, mid + w])
a = pd.DataFrame(out, columns="scale cutoff effect trials rate low high".split())
print(a.round(4).to_string(index=False))
a.to_csv("recalibrated.csv", index=False)
