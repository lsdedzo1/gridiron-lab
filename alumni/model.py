"""Build school lineups from frozen player grades and a three-season QB panel."""

import re

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment, nnls


def key(x):
    if x.strip().lower() == "byron murphy ii":
        return "byronmurphydt"
    return re.sub(r"(jr|sr|iii|ii|iv)$", "", re.sub("[^a-z]", "", x.lower()))


s = pd.read_csv("stats.csv")
s["id"] = s.player.map(key)
past = {
    y: s[s.year == y]
    .pivot_table(index="id", columns="metric", values="value")
    .fillna(0)
    for y in [2024, 2025]
}
s = (
    s[s.year == 2026]
    .pivot_table(index="id", columns="metric", values="value")
    .fillna(0)
)
O = [
    "QB RB WR WR WR TE OT G C G OT",
    "QB RB WR WR TE TE OT G C G OT",
    "QB RB RB WR WR TE OT G C G OT",
    "QB RB WR WR WR WR OT G C G OT",
]
D = [
    "DE DE DT DT LB LB CB CB CB S S",
    "DE DE DT DT LB LB LB CB CB S S",
    "DE DT DT LB LB LB LB CB CB S S",
    "DE DE DT DT LB LB CB CB S S S",
]
swap = {
    "DE": {"LB": 0.38, "DT": 0.48},
    "DT": {"DE": 0.55},
    "LB": {"DE": 0.55, "S": 0.64},
    "S": {"CB": 0.32},
    "CB": {"S": 0.82},
    "OT": {"G": 0.55},
    "G": {"OT": 0.28, "C": 0.19},
    "C": {"G": 0.53},
    "RB": {"FB": 0.25},
}
r = pd.read_csv("players.csv")
plain = pd.read_csv("plain_players.csv")
if not r[["player", "pos", "team"]].equals(plain[["player", "pos", "team"]]):
    raise ValueError("Player snapshots must be in the same order")
r.team = r.team.replace({"WSH": "WAS"})
r.rating = 0.60 * r.rating + 0.4 * plain.rating
r["sd"] = np.where(r.basis == "prior", 0.68, 0.39)


def anyp(d):
    n = d.pass_att + d.pass_sacked
    return (d.pass_yd + 20 * d.pass_td - 45 * d.pass_int - 7 * d.pass_sacked) / n, n


x, n = anyp(s)
mu = np.average(x[n > 60], weights=n[n > 60])
tau = max(0.38, np.average((x[n > 150] - mu) ** 2, weights=n[n > 150]) - 105 / 350)
for j, a in r[r.pos == "QB"].iterrows():
    den = 1 / tau
    num = (mu - 0.68) / tau
    reps = 0
    for df, w in [(past[2024], 0.24), (past[2025], 0.5), (s, 1)]:
        if a.id in df.index and df.loc[a.id].pass_att > 0:
            val, k = anyp(df.loc[a.id])
            den += w * k / 105
            num += w * k * val / 105
            reps += w * k
    r.loc[j, "rating"] = (
        (num / den - mu) * 0.88
        + min(0.6, reps / 800)
        + s.rush_yd.get(a.id, 0) / 950
        - 0.42
    )
    r.loc[j, "sd"] = np.sqrt(1 / den + 0.07)
    r.loc[j, "basis"] = "QB posterior" if reps else "prior"

groups = "QB RB WR TE OT G C DE DT LB CB S".split()
role = dict(zip(groups, [0, 1, 2, 2, 3, 3, 3, 4, 4, 5, 6, 6]))
schools = r.school.unique()
N = len(schools)


def lineup():
    rows = []
    bench = []
    for school, f in r.groupby("school", sort=False):
        used = set()
        first = []
        for side, forms in zip("OD", [O, D]):
            opts = []
            for j, form in enumerate(forms):
                slots = form.split()
                fit = np.array(
                    [
                        [0 if v == p else swap.get(p, {}).get(v, 500) for v in f.pos]
                        for p in slots
                    ]
                )
                m = f.rating.values - fit - 0.8 * (f.pos.values == "QB") * f.sd.values
                ix = linear_sum_assignment(
                    -np.c_[m - 5 * (fit > 0), np.full((11, 11), -100)]
                )[1]
                opts.append(
                    (
                        sum(m[k, t] if t < len(f) else -100 for k, t in enumerate(ix))
                        - 0.15 * j,
                        j,
                        slots,
                        ix,
                        fit,
                    )
                )
            _, j, slots, ix, fit = max(opts, key=lambda o: o[0])
            for k, (slot, z) in enumerate(zip(slots, ix)):
                idx = f.index[z] if z < len(f) else -1
                used.add(idx)
                first.append((slot, idx, fit[k, z] if idx >= 0 else 0))
                rows.append(
                    [
                        school,
                        side,
                        j,
                        slot,
                        idx,
                        r.player[idx] if idx >= 0 else "Replacement",
                        r.pos[idx] if idx >= 0 else "-",
                    ]
                )
        for slot, idx, cost in first:
            candidates = [i for i in f.index if i not in used and r.pos[i] == slot]
            sub = max(candidates, key=lambda i: r.rating[i], default=-1)
            used.add(sub)
            bench.append(
                [
                    idx,
                    cost,
                    sub,
                    role[slot],
                    r.player[sub] if sub >= 0 else "Replacement",
                ]
            )
    t = pd.concat(
        [
            pd.DataFrame(
                rows, columns="school side set slot idx player native".split()
            ),
            pd.DataFrame(bench, columns="starter cost backup unit reserve".split()),
        ],
        axis=1,
    )
    return t


t = lineup()
ix = t.idx.values.reshape(N, 22)
sub = t.backup.values.reshape(N, 22)
pen = t.cost.values.reshape(N, 22)
W = np.array([(t.unit.values.reshape(N, 22) == k).astype(float) for k in range(7)])
W /= W.sum(-1, keepdims=True)
teams = sorted(r.team.unique())
Z = np.zeros((32, 7))
for a in r.itertuples():
    if a.pos in role:
        Z[teams.index(a.team), role[a.pos]] += max(0, a.rating + 0.35)
Z = (Z - Z.mean(0)) / Z.std(0)
games = pd.read_csv("games.csv").query("season==2026")
Y = np.array(
    [
        [
            pd.concat([games[games.home == u][x], games[games.away == u][y]]).mean()
            for u in teams
        ]
        for x, y in [("hscore", "ascore"), ("ascore", "hscore")]
    ]
)
prior = np.array([0.31, 0.19, 0.23, 0.27, 0.46, 0.21, 0.33])
emp = []
for z, y in [(Z[:, :4], Y[0]), (Z[:, 4:], -Y[1])]:
    b = nnls(
        np.vstack([z, 5 * np.eye(z.shape[1])]),
        np.r_[y - y.mean(), np.zeros(z.shape[1])],
    )[0]
    emp.extend(b / b.sum())
emp = np.array(emp)


def export():
    r.to_csv("ratings.csv", index=False)
    t.to_csv("lineups.csv", index=False)
    pd.DataFrame(
        dict(
            group="QB RB receivers OL DL LB DB".split(), prior=prior, observational=emp
        )
    ).to_csv("weights.csv", index=False)


kick = []
for school in schools:
    kick.append(
        max(
            [
                (s.fgm[i] - 0.86 * s.fga[i]) / (s.fga[i] + 35)
                for i in r[(r.school == school) & (r.pos == "PK")].id
                if i in s.index and s.fga[i] > 0
            ],
            default=0,
        )
    )


def units(vals):
    return np.einsum("uni,...ni->...nu", W, vals)


main = units(np.r_[r.rating, -1.85][ix] - pen)


def strengths(v, w):
    q, b, c, l, f, m, d = np.moveaxis(v, -1, 0)
    a, h, j, k, u, y, z = w
    P = (a * q + j * c + k * 0.55 * l) / 0.59
    R = (h * b + k * 0.45 * l) / 0.41
    C = (0.5 * u * f + 0.28 * y * m + z * d) / 0.59
    B = (0.5 * u * f + 0.72 * y * m) / 0.41
    return np.stack([P, R, C, B, l, f], -1)


def scale(w):
    p, b, c, d, *_ = strengths(main, w).T
    A = 0.59 * p + 0.41 * b
    B = 0.59 * c + 0.41 * d
    return A.mean(), B.mean(), 2.53 / A.std(), 2.29 / B.std()
