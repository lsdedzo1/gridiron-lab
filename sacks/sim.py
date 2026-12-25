import multiprocessing as mp
import os

import numpy as np
import pandas as pd
from inputs import load
from scipy.optimize import brentq
from scipy.special import expit
from solver import design, make_solver

_, df, test = load("plays.csv.gz")
M, P, F, G = design(test, test.season >= 2022)
theta = (
    pd.read_csv("fixed.csv")
    .set_index("term")
    .log_odds.reindex(F, fill_value=0)
    .to_numpy()
)
theta[1] = 0
theta[[i for i, k in enumerate(F) if k.startswith("year")]] = 0
theta[0] = 0
base = M[:, : len(F)] @ theta
x = M[:, 1].toarray().ravel()

solve = make_solver(M, P)
rate = df.sack.mean()


def run(arg):
    mult, effects, rep = arg
    rng = np.random.default_rng(916417 + rep)
    a = rng.normal(size=len(P)) * mult / np.sqrt(P)
    a[: len(F)] = 0
    eta = base + M @ a
    shift = brentq(lambda k: expit(eta + k).mean() - rate, -6, 0)
    eta += shift
    # Reuse identical draws for all treatment sizes in one trial.
    draws = rng.random(len(eta))
    baseline = expit(eta)
    results = []
    for effect in effects:
        beta = (
            0
            if effect == 0
            else brentq(
                lambda k, effect=effect: (expit(eta + k) - baseline).mean() + effect,
                -1,
                0,
            )
        )
        response = (draws < expit(eta + beta * x)).astype(float)
        results.append((mult, effect, rep, beta, solve(response)[1]))
    return results


def write(pool, filename, seeds, effects):
    tasks = ((scale, effects, rep) for rep in seeds for scale in (1, 1.5))
    with open(filename, "w") as f:
        print("scale,effect,rep,true_beta,estimate", file=f)
        for batch in pool.imap(run, tasks, chunksize=3):
            for result in batch:
                print(*result, sep=",", file=f)


if __name__ == "__main__":
    with mp.get_context("fork").Pool(int(os.getenv("WORKERS", "4"))) as pool:
        write(pool, "sim.csv", range(600), [0, 0.005, 0.0075, 0.01])
        write(pool, "null.csv", range(1000, 2500), [0])
