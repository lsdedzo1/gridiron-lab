"""Fit development models and generate rolling predictions."""

import numpy as np
import pandas as pd
from inputs import load
from scipy.special import expit
from solver import design, fit, se

if __name__ == "__main__":
    all_dev, df, test = load("plays.csv.gz")
    rows = []
    for label, d, scale, control in [
        ("main", df, 1, True),
        ("weak_pool", df, 1.6, True),
        ("strong_pool", df, 0.6, True),
        ("six_pairs", df[df.known >= 6], 1, True),
        ("ten_pairs", df[df.known == 10], 1, True),
        ("no_line_effects", df, 1, False),
        ("include_missing_down", all_dev, 1, True),
        ("known_qb", df[df.qb != "unknown"], 1, True),
    ]:
        M, P, F, G = design(d, d.season <= 2021, scale=scale, control=control)
        y = d.sack.values
        b = fit(M, y, P)
        p = expit(M @ b)
        err = se(M, p, P)
        rows.append(
            [
                label,
                len(d),
                int(y.sum()),
                d.x.std(),
                b[1],
                err,
                np.exp(b[1]),
                np.exp(b[1] - 1.96 * err),
                np.exp(b[1] + 1.96 * err),
                np.mean(expit(M @ b + b[1]) - p),
            ]
        )
        if label == "main":
            pd.DataFrame({"term": F, "log_odds": b[: len(F)]}).to_csv(
                "fixed.csv", index=False
            )
    result = pd.DataFrame(
        rows,
        columns="model n sacks X_SD beta approx_SE OR low high average_change".split(),
    )
    result.to_csv("fit.csv", index=False)
    print(result.round(5).to_string(index=False))
    rows = []
    for year in (2019, 2020, 2021):
        d = df[df.season <= year]
        train = (d.season < year).values
        y = d.sack.values
        for inc in (False, True):
            M, P, F, G = design(d, train, inc)
            b = fit(M[train], y[train], P)
            p = expit(M[~train] @ b)
            o = y[~train]
            rows.append(
                [
                    year,
                    inc,
                    len(p),
                    np.mean((p - o) ** 2),
                    -np.mean(o * np.log(p) + (1 - o) * np.log(1 - p)),
                    p.mean(),
                    o.mean(),
                ]
            )
    out = pd.DataFrame(
        rows, columns="year familiarity n Brier loss forecast actual".split()
    )
    out.to_csv("rolling.csv", index=False)
    print(out)
