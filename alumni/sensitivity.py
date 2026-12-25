import numpy as np
import pandas as pd
from model import W, ix, pen, r, scale, sub
from scipy.stats import qmc
from seasons import rates
from tactics import mix

# expected linear matchup margin, no random football noise
factors = [
    "QB weight",
    "OL weight",
    "DL weight",
    "injuries",
    "unknown rating",
    "replacement",
    "offense scale",
    "defense scale",
    "pass share",
    "QB differential",
    "OL differential",
]


def proxy(X):
    def project(i):
        vals = np.where(
            (r.basis == "prior").values[np.maximum(ix[i], 0)],
            -0.8 + 0.7 * X[:, 4, None],
            r.rating.values[ix[i]],
        )
        vals = np.where(ix[i] < 0, -1.35 - X[:, 5, None], vals - pen[i])
        backups = np.where(sub[i] < 0, -1.35 - X[:, 5, None], r.rating.values[sub[i]])
        q, b, c, l, f, m, d = (
            (vals + rates[i] * (0.5 + X[:, 3, None]) * (backups - vals)) @ W[:, i].T
        ).T
        sign = 1 if i == 0 else -1
        q += sign * 0.42 * (X[:, 9] - 0.5)
        l += sign * 0.6 * (X[:, 10] - 0.5)
        a = 0.21 + 0.18 * X[:, 0]
        k = 0.19 + 0.14 * X[:, 1]
        u = 0.34 + 0.27 * X[:, 2]
        pa = 0.47 + 0.2 * X[:, 8]
        off = (
            pa * (a * q + (0.81 - a - k) * c + 0.55 * k * l) / 0.59
            + (1 - pa) * (0.19 * b + 0.45 * k * l) / 0.41
        )
        de = u * f + 0.19 * m + (0.81 - u) * d
        return off * scale(mix)[2] * (0.8 + 0.4 * X[:, 6]) + de * scale(mix)[3] * (
            0.8 + 0.4 * X[:, 7]
        )

    return project(0) - project(2)


A, B = np.split(qmc.Sobol(2 * len(factors), seed=145).random_base2(14), 2, axis=1)
x = proxy(A)
y = proxy(B)
v = x.var()
rows = []
for k, name in enumerate(factors):
    C = A.copy()
    C[:, k] = B[:, k]
    z = proxy(C)
    rows.append(
        [name, 1 - ((y - z) ** 2).mean() / (2 * v), ((x - z) ** 2).mean() / (2 * v)]
    )
df = pd.DataFrame(rows, columns=["factor", "first", "total"]).sort_values(
    "total", ascending=False
)
df.to_csv("sensitivity.csv", index=False)
print(df.round(3))
