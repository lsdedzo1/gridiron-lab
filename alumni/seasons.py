import numpy as np
import pandas as pd
from engine import play
from model import (
    N,
    W,
    emp,
    ix,
    pen,
    prior,
    r,
    scale,
    schools,
    strengths,
    sub,
    t,
    units,
)
from scipy.stats import qmc
from tactics import K, default, mix, pair

GA = pd.read_csv("ga.csv", index_col=0).values
random = pd.read_csv("random.csv", index_col=0).values
rates = np.array([0.045, 0.115, 0.08, 0.07, 0.085, 0.085, 0.075])[
    t.unit.values.reshape(N, 22)
]


def tournament(
    seed,
    seasons,
    weights,
    policy,
    penalty,
    absence_scale,
    unknown,
    power,
    interaction,
    depth=True,
    ids=None,
):
    rng = np.random.default_rng(seed)
    scaling = scale(weights)
    scaling = scaling[:2] + (scaling[2] * power, scaling[3] * power)
    # common school and position effects persist for a season
    if ids is None:
        ids = np.arange(N)
    team_count = len(ids)
    row = np.arange(seasons)[:, None]
    left, right = np.triu_indices(team_count, 1)
    ratings = (
        np.where(r.basis == "prior", unknown, r.rating)
        + rng.normal(size=(seasons, len(r))) * r.sd.values
    )
    ratings = np.c_[ratings, np.full(seasons, -penalty)]
    start = ratings[:, ix] - pen
    reserves = ratings[:, sub] if depth else -penalty
    gap = start - reserves
    starting_units = units(start)
    shared = rng.normal(0, 0.115, (seasons, N, 1)) + rng.normal(
        0, 0.12, (seasons, N, 7)
    )

    def games(i, j):
        def onfield(team_ids):
            loss = (
                rng.random((*team_ids.shape, 22)) < rates[team_ids] * absence_scale
            ) * gap[row, team_ids]
            return strengths(
                starting_units[row, team_ids]
                + shared[row, team_ids]
                - np.einsum("ski,uski->sku", loss, W[:, team_ids, :]),
                weights,
            )

        u, v = ids[i], ids[j]
        left_strength = onfield(u)
        right_strength = onfield(v)
        x = pair(
            left_strength,
            right_strength,
            policy[u],
            policy[v],
            scaling,
            K[u],
            K[v],
            interaction,
        )
        y = play(x, int(rng.integers(2**50))).reshape((*u.shape, 5))
        margin = y[:, :, 0] - y[:, :, 1]
        return np.where(margin == 0, rng.random(u.shape) < 0.5, margin > 0)

    # Bound memory by splitting the regular schedule into 11 batches.
    win = np.concatenate(
        [
            games(
                np.broadcast_to(i, (seasons, len(i))),
                np.broadcast_to(j, (seasons, len(j))),
            )
            for i, j in zip(np.array_split(left, 11), np.array_split(right, 11))
        ],
        axis=1,
    )
    wins = np.stack(
        [
            win[:, left == i].sum(1) + (~win[:, right == i]).sum(1)
            for i in range(team_count)
        ],
        1,
    )
    assert np.all(wins.sum(1) == len(left))
    field = np.argsort(-wins + rng.random(wins.shape), axis=1)[
        :, [0, 7, 3, 4, 1, 6, 2, 5]
    ]
    playoff_rate = np.bincount(field.ravel(), minlength=team_count) / seasons
    while field.shape[1] > 1:
        i, j = field[:, ::2], field[:, 1::2]
        field = np.where(games(i, j), i, j)
    title = np.bincount(field.ravel(), minlength=team_count) / seasons
    head_to_head = np.zeros((team_count, team_count))
    head_to_head[left, right] = win.mean(0)
    head_to_head[right, left] = 1 - head_to_head[left, right]
    return np.stack([wins.mean(0), playoff_rate, title], 1), head_to_head


def run():
    out = []
    mats = []
    params = []
    k = 0
    for rep in range(4):
        for name, w, g in [
            ("prior", prior, GA),
            ("blend", mix, GA),
            ("data", 0.5 * prior + 0.5 * emp, GA),
        ]:
            for world, v in enumerate(qmc.LatinHypercube(5, seed=rep + 515).random(5)):
                k += 1
                p = [
                    1.35 + v[0],
                    0.5 + v[1],
                    -0.8 + 0.7 * v[2],
                    0.8 + 0.4 * v[3],
                    0.7 * v[4],
                ]
                z, h = tournament(733 * k, 100, w, g, *p)
                out.append(z)
                mats.append(h)
                params.append([rep, name, *p])
                if k % 15 == 0:
                    print("completed", k * 100, flush=True)
    out = np.array(out)
    M = np.mean(mats, 0)
    np.fill_diagonal(M, np.nan)
    pd.DataFrame(M, index=schools, columns=schools).to_csv("matrix.csv")
    u = pd.DataFrame(
        params, columns="rep model penalty injury prior strength interaction".split()
    )
    pd.concat([u, pd.DataFrame(out[:, :, 2], columns=schools)], axis=1).to_csv(
        "worlds.csv", index=False
    )
    res = pd.DataFrame(out.mean(0), index=schools, columns=["wins", "playoff", "title"])
    res["v3"] = pd.read_csv("v3.csv", index_col=0).title
    for label in u.model.unique():
        res[label] = out[u.model == label, :, 2].mean(0)
    for label, pol, depth in [
        ("reference", GA, True),
        ("no_depth", GA, False),
        ("generic", default, True),
        ("random", random, True),
    ]:
        res[label] = tournament(98, 1000, mix, pol, 1.85, 1, -0.53, 1, 0.35, depth)[0][
            :, 2
        ]
    ids = np.where((ix >= 0).all(1))[0]
    res["strict"] = pd.Series(
        tournament(63, 2000, mix, GA, 1.85, 1, -0.53, 1, 0.35, ids=ids)[0][:, 2],
        index=schools[ids],
    )
    res.index.name = "school"
    res.sort_values("title", ascending=False).to_csv("standings.csv")
    print(res.sort_values("title", ascending=False).head().round(3).to_string())
    print("replication", out.reshape(4, 15, N, 3).mean(1)[:, :4, 2])


if __name__ == "__main__":
    run()
