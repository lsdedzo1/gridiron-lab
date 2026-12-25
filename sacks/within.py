import numpy as np
import pandas as pd
from inputs import load
from scipy import sparse as sp
from scipy.special import expit
from solver import design, fit, se

_, df, test = load("plays.csv.gz")
out = []
for group_name in ["season_team", "qb"]:
    d = df.copy()
    d["unit_average"] = d.groupby(group_name).x.transform("mean")
    d["x"] = (d.x - d.unit_average) / df.x.std()
    M, P, F, G = design(d, d.season <= 2021)
    M = sp.hstack(
        [
            M[:, 0],
            sp.csr_matrix(d.x.values[:, None]),
            M[:, 2:],
            sp.csr_matrix(
                ((d.unit_average - d.unit_average.mean()) / df.x.std()).values[:, None]
            ),
        ],
        format="csr",
    )
    P = np.r_[P, 0.0001]
    b = fit(M, d.sack.values, P)
    err = se(M, expit(M @ b), P)
    out.append(
        [
            group_name,
            d.x.std(),
            b[1],
            err,
            b[-1],
            np.exp(b[1]),
            np.exp(b[1] - 1.96 * err),
            np.exp(b[1] + 1.96 * err),
        ]
    )
f = pd.DataFrame(
    out, columns="group SD_ratio within_beta se between_beta OR low high".split()
)
print(f.to_string(index=False))
f.to_csv("within.csv", index=False)
