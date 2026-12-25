import collections
import functools
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if len(sys.argv) != 2:
    raise SystemExit("Usage: python prepare.py RAW_DIRECTORY")
root = Path(sys.argv[1])
g = pd.read_csv("expanded.csv").query("home_pairs>=0 and away_pairs>=0")


def selected(b):
    return (
        3 <= b.week <= 5
        and b.qb_kneel != 1
        and b.qb_spike != 1
        and b.qb_dropback == 1
        and b.game_id in games
    )


def read(y, n, cols):
    f = root / f"{n}_{y}.csv"
    return pd.read_csv(
        f if f.exists() else Path(str(f) + ".gz"),
        usecols=cols.split(),
        low_memory=False,
    )


def year(y, last):
    r = read(y, "roster_weekly", "position depth_chart_position gsis_id week")
    ids = set(
        r.loc[
            r.position.isin(["OL", "T", "G", "C", "OT", "OG"])
            | r.depth_chart_position.isin(
                ["T", "G", "C", "OT", "OG", "OL", "LT", "RT", "LG", "RG"]
            ),
            "gsis_id",
        ].dropna()
    )
    qbs = set(
        r.loc[
            (r.position == "QB") | (r.depth_chart_position == "QB"), "gsis_id"
        ].dropna()
    )
    s = read(
        y,
        "play_by_play",
        "game_id play_id week posteam defteam play_type qb_dropback qb_kneel qb_spike season_type drive down ydstogo yardline_100 shotgun no_huddle score_differential half_seconds_remaining "
        + ("sack" if y <= 2021 else ""),
    )
    s = s[s.play_type.isin(["run", "pass"]) & s.season_type.eq("REG")].drop_duplicates(
        ["game_id", "play_id"]
    )
    a = (
        read(y, "pbp_participation", "nflverse_game_id play_id offense_players")
        .rename(columns={"nflverse_game_id": "game_id"})
        .drop_duplicates(["game_id", "play_id"], keep=False)
    )
    s = s.merge(a, on=["game_id", "play_id"], how="inner")
    if y < 2020:
        s = s.replace({"LV": "OAK"})
    current = collections.defaultdict(set)
    rows = []

    @functools.lru_cache(None)
    def calc(line):
        scores = [
            len(last[i] & last[j]) / len(last[i] | last[j])
            for i, j in itertools.combinations(line, 2)
            if i in last and j in last
        ]
        return len(scores), np.mean(scores) if scores else 0.0

    for k, b in enumerate(s.itertuples()):
        if not isinstance(b.offense_players, str):
            continue
        f = set(b.offense_players.split(";"))
        if len(f) != 11 or not all(i.startswith("00-") for i in f):
            continue
        for i in f:
            current[i].add(k)
        if y == 2016 or not selected(b):
            continue
        line = tuple(sorted(f & ids))
        if len(line) != 5:
            continue
        n, x = calc(line)
        if n == 0:
            continue
        qb = sorted(f & qbs)
        qb = qb[0] if len(qb) == 1 else "unknown"
        workload = [len(last.get(i, ())) for i in line]
        rows.append(
            [
                y,
                b.game_id,
                b.week,
                b.posteam,
                b.defteam,
                n,
                x,
                getattr(b, "sack", None),
                qb,
                "/".join(line),
                b.play_id,
                b.drive,
                b.down,
                b.ydstogo,
                b.yardline_100,
                b.shotgun,
                b.no_huddle,
                b.score_differential,
                b.half_seconds_remaining,
                np.log1p(workload).mean(),
                sum(a == 0 for a in workload),
            ]
        )
    return current, rows


games = set(g.game_id)
last = {}
out = []
for y in range(2016, 2026):
    last, rows = year(y, last)
    out.extend(rows)
    print(y, len(rows), flush=True)
d = pd.DataFrame(
    out,
    columns="season game week team opp known x sack qb line play drive down distance yard shotgun hurry margin time exp rookies".split(),
)
assert d[d.season >= 2022].sack.isna().all()
assert not d.duplicated(["game", "play"]).any()
d.to_csv("plays.csv.gz", index=False)
print(
    d.groupby("season").agg(
        n=("qb", "size"),
        missing=("qb", lambda a: sum(a == "unknown")),
        units=("line", "nunique"),
        sacks=("sack", "count"),
    )
)
print(d.isna().sum())
