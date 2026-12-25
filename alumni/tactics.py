import numpy as np
import pandas as pd
from engine import play
from model import N, emp, export, kick, main, prior, scale, schools, strengths

off, slope = np.loadtxt("calibration.txt")
mix = 0.75 * prior + 0.25 * emp
default = np.tile([0.55, 0.27, 1.5], (N, 1))
K = np.array(kick)


def side(a, b, g, h, sc, k, fit=0.35):
    p, r, c, d, l, f = np.moveaxis(a, -1, 0)
    _, _, C, B, L, F = np.moveaxis(b, -1, 0)
    u, v, so, sd = sc
    passrate, _, four = np.moveaxis(g, -1, 0)
    blitz = h[..., 1]
    # protection versus rush affects sacks, mismatches alter explosive opportunity
    block = np.clip(l - F, -2, 2)
    P = (
        (p - u) * so
        - (C - v) * sd
        + fit * np.tanh(p) * np.tanh(block)
        - 16 * (passrate - 0.55) ** 2
        + 9 * (blitz - 0.27) ** 2
        + 4 * (blitz - 0.27) * block
    )
    R = (
        (r - u) * so
        - (B - v) * sd
        - 16 * (passrate - 0.55) ** 2
        + 9 * (blitz - 0.27) ** 2
    )
    return np.stack(
        np.broadcast_arrays(
            np.clip((P + off) / slope, -13, 13),
            np.clip((R + off) / slope, -13, 13),
            passrate,
            blitz,
            k,
            block,
            four,
        ),
        -1,
    )


def pair(a, b, g, h, sc, k, j, fit=0.35):
    return np.concatenate(
        [side(a, b, g, h, sc, k, fit), side(b, a, h, g, sc, j, fit)], -1
    )


def train():
    export()
    rng = np.random.default_rng(209)
    s = strengths(main, mix)
    sc = scale(mix)
    lo = np.array([0.4, 0.14, 0.6])
    hi = np.array([0.73, 0.44, 3.4])

    def evaluate(pop, opp, other, reps, seed):
        i = np.arange(N)[None, :, None]
        j = other[None, :, :]
        inp = pair(s[i], s[j], pop[:, :, None, :], opp[j], sc, K[i], K[j])
        z = play(inp, seed).reshape(len(pop), N, reps, 5)
        return (z[..., 0] - z[..., 1]).mean(2)

    def opponents(k):
        return (np.arange(N)[:, None] + rng.integers(1, N, (N, k))) % N

    logs = []
    finals = []
    randos = []
    for rep in range(3):
        pop = rng.uniform(lo, hi, (12, N, 3))
        pop[0] = default
        archive = [default]
        pool = []
        history = []
        for gen in range(10):
            opp = (archive[-1] + archive[rng.integers(len(archive))]) / 2
            other = opponents(24)

            def select(pop, seed, opp=opp, other=other):
                score = evaluate(pop, opp, other, 24, seed)
                return pop[np.argsort(-score, axis=0)[:4], np.arange(N)]

            elite = select(pop, 3000 * rep + gen)
            pool.append(select(rng.uniform(lo, hi, pop.shape), 3000 * rep + gen)[0])
            archive.append(elite[0])
            history.append(elite.mean(0))
            a, b = elite[rng.integers(4, size=(2, 8, N)), np.arange(N)]
            pop = np.concatenate(
                [
                    elite,
                    np.clip(
                        np.where(rng.random(a.shape) < 0.5, a, b)
                        + rng.normal(size=a.shape) * (hi - lo) * 0.09,
                        lo,
                        hi,
                    ),
                ]
            )
        finals.append(np.mean(history[-5:], 0))
        randos.append(np.mean(pool, 0))
    for rep in range(3):
        rivals = finals[(rep + 1) % 3]
        other = opponents(600)
        for label, policy in zip(
            ["generic", "GA", "random"], [default, finals[rep], randos[rep]]
        ):
            logs.append(
                [
                    rep,
                    label,
                    evaluate(policy[None], rivals, other, 600, 9000 + rep).mean(),
                ]
            )
    pd.DataFrame(logs, columns=["seed", "policy", "margin"]).to_csv(
        "policy_test.csv", index=False
    )
    for name, genes in [("ga", finals), ("random", randos)]:
        pd.DataFrame(
            np.mean(genes, 0), index=schools, columns=["pass", "blitz", "fourth"]
        ).to_csv(name + ".csv")


if __name__ == "__main__":
    train()
