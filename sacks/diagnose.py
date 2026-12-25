import numpy as np
import pandas as pd
from inputs import load
from scipy.special import expit
from solver import design, fit, se

_, df, test = load("plays.csv.gz")


def diagnostics(d):
    M, P, F, G = design(d, d.season <= 2021)
    y = d.sack.values
    b = fit(M, y, P)
    p = expit(M @ b)
    return b[1], se(M, p, P, tolerance=1e-7), max(abs(M.T @ (p - y) + b * P))


out = []
for yr in range(2017, 2022):
    out.append([yr, *diagnostics(df[df.season != yr])])
print(out)
pd.DataFrame(out, columns=["excluded", "beta", "SE", "maxgrad"]).to_csv(
    "omit.csv", index=False
)
d = pd.read_csv("rolling.csv")
for k, t in d.groupby("familiarity"):
    print(k, np.average(t.Brier, weights=t.n), np.average(t.loss, weights=t.n))
print(
    df.sack.mean(),
    len(test),
    df.qb.nunique(),
    df.line.nunique(),
    df.game.nunique(),
    df.drive.isna().sum(),
)
