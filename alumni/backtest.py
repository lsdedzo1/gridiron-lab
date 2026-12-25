import numpy as np
import pandas as pd
from engine import base, play

v = pd.read_csv("validation.csv")
g = pd.read_csv("games.csv").query("season==2025")
mean = g[["hscore", "ascore"]].values.mean()
# solve for neutral points and marginal response using synthetic games
p = np.repeat([-3.0, 0.0, 3.0], 12000)
z = play(base(p, -p), 4001)
mid = z[p == 0]
offset = mean - mid[:, :2].mean()
slope = (z[p == 3, 0].mean() - z[p == -3, 0].mean()) / 6
np.savetxt("calibration.txt", [offset, slope])
print("neutral outputs", mid.mean(0), "target", mean, "offset slope", offset, slope)


def test(a, b, seed):
    x = base((a - mean + offset) / slope, (b - mean + offset) / slope)
    scores = play(np.repeat(x, 1200, 0), seed).reshape(len(v), 1200, 5)
    return (np.sign(scores[:, :, 0] - scores[:, :, 1]).mean(1) + 1) / 2, scores[
        :, :, :2
    ].mean(1)


y = (np.sign(v.hscore - v.ascore) + 1) / 2
for k in ["pred", "base"]:
    prob, est = test(v[k + "_home"].values, v[k + "_away"].values, 77)
    print(
        k,
        "Brier",
        np.mean((prob - y) ** 2),
        "margin MAE",
        np.mean(abs(est[:, 0] - est[:, 1] - v.hscore + v.ascore)),
    )
    v[k + "_play_prob"] = prob
v.to_csv("playtest.csv", index=False)
