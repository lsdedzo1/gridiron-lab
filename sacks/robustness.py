import pandas as pd
from inputs import load
from solver import design, fit

_, df, test = load("plays.csv.gz")
rows = []
for label, d in [("all", df), ("omit19", df[df.season != 2019])]:
    for k in ["team", "opp", "qb"]:
        for val, n in d[k].value_counts().head(32 if k != "qb" else 10).items():
            rows.append((label, k, val))


def one(arg):
    label, k, val = arg
    d = df if label == "all" else df[df.season != 2019]
    d = d[d[k] != val]
    M, P, F, G = design(d, d.season <= 2021)
    b = fit(M, d.sack.values, P)
    return [label, k, val, b[1]]


if __name__ == "__main__":
    from multiprocessing import get_context

    with get_context("fork").Pool(2) as pool:
        r = pool.map(one, rows)
    f = pd.DataFrame(r, columns=["period", "omit_type", "omit_id", "beta"])
    f.to_csv("influence.csv", index=False)
    print(f.groupby(["period", "omit_type"]).beta.agg(["min", "max"]))
