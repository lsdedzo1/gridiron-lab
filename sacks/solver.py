"""Sparse design, penalized logistic objective and local curvature. No file I/O."""

import numpy as np
import pandas as pd
from scipy import sparse as sp
from scipy.optimize import minimize
from scipy.special import expit

group = {
    "qb": 0.26,
    "season_team": 0.15,
    "season_def": 0.21,
    "line": 0.14,
    "game": 0.10,
    "driveid": 0.12,
    "blocker": 0.085,
}


def design(d, train, include=True, scale=1, control=True):
    cols = (["x"] if include else []) + [
        "known",
        "exp",
        "rookies",
        "distance",
        "yard",
        "shotgun",
        "hurry",
        "margin",
        "short",
        "red",
        "home",
        "week",
    ]
    A = d[cols].copy()
    for j in (2, 3, 4):
        A["down" + str(j)] = (d.down == j).astype(int)
    # No held-out outcomes used. For a new season the intercept is common.
    for yr in sorted(d.loc[train, "season"].unique())[1:]:
        A["year" + str(yr)] = (d.season == yr).astype(int)
    A = A.fillna(A.loc[train].median())
    A = (A - A.loc[train].mean()) / A.loc[train].std().replace(0, 1)
    A.insert(0, "constant", 1.0)
    matrices = [sp.csr_matrix(A.values)]
    pen = [0.0001] + [0.0001 if j == "x" else 4 for j in A.columns[1:]]
    groups = {}
    for k, sd in group.items():
        if not control and k in ["line", "blocker"]:
            continue
        a = (
            d.line.str.split("/", expand=True).values
            if k == "blocker"
            else d[[k]].values
        )
        codes, labels = pd.factorize(a.ravel())
        n = len(codes)
        mat = sp.csr_matrix(
            (np.ones(n), (np.repeat(np.arange(len(d)), a.shape[1]), codes)),
            shape=(len(d), len(labels)),
        )
        groups[k] = slice(len(pen), len(pen) + len(labels))
        matrices.append(mat)
        pen.extend([1 / (sd * scale) ** 2] * len(labels))
    return sp.hstack(matrices, format="csr"), np.array(pen), A.columns, groups


def make_solver(M, pen):
    """Cache scaling and the transpose for repeated responses on the same design."""
    transpose = M.T
    norm = 1 / np.sqrt(0.06 * np.asarray(M.power(2).sum(axis=0)).ravel() + pen)

    def fn(b, y):
        a = b * norm
        eta = M @ a
        return np.logaddexp(0, eta).sum() - eta @ y + 0.5 * pen @ (a * a), norm * (
            transpose @ (expit(eta) - y) + pen * a
        )

    init = np.zeros(len(pen))
    init[0] = -2.7 / norm[0]

    def solve(y):
        opt = minimize(
            fn,
            init,
            args=(y,),
            jac=True,
            method="L-BFGS-B",
            options={"ftol": 1e-11, "maxiter": 250},
        )
        if not opt.success:
            raise RuntimeError(opt.message)
        return opt.x * norm

    return solve


def fit(M, y, pen):
    return make_solver(M, pen)(y)


def se(M, p, pen, tolerance=1e-6):
    from scipy.sparse.linalg import LinearOperator, cg

    w = p * (1 - p)
    v = np.zeros(len(pen))
    v[1] = 1
    D = 1 / np.sqrt(M.power(2).T @ w + pen)
    H = LinearOperator(
        (len(v), len(v)), matvec=lambda x: D * (M.T @ (w * (M @ (D * x))) + pen * D * x)
    )
    b, info = cg(H, v * D, rtol=tolerance)
    if info != 0:
        raise RuntimeError(f"Curvature solve failed with status {info}")
    return np.sqrt(b[1] * D[1])
