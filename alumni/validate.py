"""Rolling NFL score validation. Run from directory containing games.csv."""

import csv
import math
from pathlib import Path

import numpy as np

with open("games.csv") as source:
    rows = list(csv.DictReader(source))
clubs = sorted(set(g["home"] for g in rows))
assert len(clubs) == 32 and len(rows) == 768
X = []
Y = []
t = []
for g in rows:
    t.append((int(g["season"]) - 2024) * 18 + int(g["week"]))
    for a, b, p, h in [("home", "away", "hscore", 1), ("away", "home", "ascore", -1)]:
        x = np.zeros(66)
        x[:2] = [1, h]
        x[2 + clubs.index(g[a])] = 1
        x[34 + clubs.index(g[b])] = -1
        X.append(x)
        Y.append(int(g[p]))
X = np.array(X)
Y = np.array(Y)
t = np.array(t)


def fit(w):
    weights = np.repeat(np.where(t < w, 2.0 ** ((t - w) / 18.0), 0.0), 2)
    A = X.T * weights
    return np.linalg.solve(A @ X + np.diag([0, 0] + [6] * 64), A @ Y)


def forecast(w):
    coef = fit(w)
    take = np.repeat(t == w, 2)
    actual = Y[take].reshape(-1, 2)
    est = (X[take] @ coef).reshape(-1, 2)
    avg = (X[take, :2] @ coef[:2]).reshape(-1, 2)
    return coef, actual, est, avg


def margin(y):
    return y[:, 0] - y[:, 1]


sigma = np.sqrt(
    np.mean(
        np.concatenate(
            [
                (margin(y) - margin(e)) ** 2
                for c, y, e, b in map(forecast, range(19, 37))
            ]
        )
    )
)


def prob(m):
    return np.array([0.5 + 0.5 * math.erf(x / (math.sqrt(2) * sigma)) for x in m])


def metrics(y, e):
    m = margin(y)
    pred = margin(e)
    return [
        np.mean((prob(pred) - (0.5 + 0.5 * np.sign(m))) ** 2),
        np.mean(abs(m - pred)),
        np.mean(abs(y - e)),
        np.sqrt(np.mean((m - pred) ** 2)),
    ]


out = []
pooled = []
sd = []
for w in range(37, 52):
    c, y, e, b = forecast(w)
    pooled.append([y, e, b])
    sd.append([np.std(c[2:34]), np.std(c[34:])])
    for i, j in enumerate(np.where(t == w)[0]):
        out.append(
            [*rows[j].values(), *e[i], prob(margin(e))[i], *b[i], prob(margin(b))[i]]
        )
with open("validation.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(
        [
            *rows[0],
            "pred_home",
            "pred_away",
            "p_home",
            "base_home",
            "base_away",
            "base_p_home",
        ]
    )
    wr.writerows(out)
y, e, b = [np.concatenate(z) for z in zip(*pooled)]
s = np.mean(sd, axis=0)
report = f"""# Rolling NFL score check

We predicted all {len(out)} games from Weeks 1–15 of 2026. Each week used only earlier scores, including prior weeks of 2026 as they became available. No current-week results entered that week's fit. The 2026 scores played no role in selecting the error scale.

| Forecast | Brier | Margin MAE | Team score MAE | Margin RMSE |
|---|---:|---:|---:|---:|
"""
for name, a in [("Offense and defense", e), ("League average with home advantage", b)]:
    report += (
        "| " + name + " | " + " | ".join(f"{v:.4f}" for v in metrics(y, a)) + " |\n"
    )
report += f"""
Lower is better. Brier is mean squared error of home win probability against a win (1), tie (0.5), or loss (0). The other measures are in points. The baseline uses the same fitted league mean and home advantage without team effects.

Each team score equals a common intercept plus a signed venue effect plus its offense minus opposing defense. Each game generates two observations. Ridge penalizes team effects with six units of weight and leaves intercept and venue unpenalized. Scores have an 18-week half-life with offseasons skipped, starting in 2024. Designated hosts include neutral-site hosts. Both forecasts use a normal margin distribution with a common {sigma:.2f}-point residual scale estimated by rolling through 2025.

Across the 32 clubs, the average weekly standard deviation of fitted offense was **{s[0]:.2f} points** per game and defense **{s[1]:.2f} points** per game. These are shrunk estimates from all scoring phases. They describe NFL teams and do not independently validate player grades, college rosters, strategy effects or tournament odds.
"""
Path("validation.md").write_text(report)
print(report)
