"""Check frozen inputs and generated study outputs without fitting models."""

import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "out/alumni"
S = ROOT / "out/sacks"


class DataTests(unittest.TestCase):
    def test_sack_mask(self):
        plays = pd.read_csv(ROOT / "data/sacks/plays.csv.gz")
        self.assertFalse(plays.duplicated(["game", "play"]).any())
        self.assertTrue(plays[plays.season >= 2022].sack.isna().all())
        self.assertTrue(plays[plays.season < 2022].sack.notna().all())
        self.assertTrue(plays.x.between(0, 1).all())
        self.assertTrue(plays.line.map(lambda x: len(set(x.split("/"))) == 5).all())

    def test_players(self):
        players = pd.read_csv(ROOT / "data/alumni/players.csv")
        self.assertEqual(len(players), 744)
        self.assertEqual(players.school.nunique(), 22)
        self.assertFalse(players.duplicated(["player", "team"]).any())


@unittest.skipUnless((A / "standings.csv").exists(), "Run python run.py alumni first")
class LeagueTests(unittest.TestCase):
    def test_lineups(self):
        roster = pd.read_csv(A / "lineups.csv")
        self.assertTrue((roster.groupby(["school", "side"]).size() == 11).all())
        ids = np.r_[roster.idx, roster.backup]
        self.assertEqual(len(np.unique(ids[ids >= 0])), sum(ids >= 0))
        self.assertEqual(sum(roster.idx < 0), 38)

    def test_champions(self):
        results = pd.read_csv(A / "standings.csv", index_col=0)
        self.assertAlmostEqual(results.playoff.sum(), 8)
        self.assertAlmostEqual(results.title.sum(), 1)
        self.assertAlmostEqual(results.wins.sum(), 231)
        np.testing.assert_allclose(
            results.loc[["Alabama", "Georgia", "Ohio State"], "title"] * 6000,
            [1744, 1434, 943],
        )

    def test_schedule(self):
        h = pd.read_csv(A / "matrix.csv", index_col=0)
        self.assertTrue(np.allclose((h + h.T).fillna(1), 1))
        self.assertEqual(h.shape, (22, 22))


@unittest.skipUnless((S / "fit.csv").exists(), "Run python run.py sacks first")
class StudyTests(unittest.TestCase):
    def test_estimates(self):
        main = pd.read_csv(S / "fit.csv", index_col=0).loc["main"]
        self.assertEqual(main.n, 17247)
        self.assertEqual(main.sacks, 1086)
        self.assertAlmostEqual(main.OR, 0.9042, places=4)

    def test_rolling(self):
        d = pd.read_csv(S / "rolling.csv")
        self.assertEqual(d.year.max(), 2021)
        self.assertEqual(len(d), 6)
        self.assertEqual(
            (
                d.pivot(index="year", columns="familiarity", values="Brier")
                .diff(axis=1)
                .iloc[:, 1]
                < 0
            ).sum(),
            1,
        )

    @unittest.skipUnless((S / "recalibrated.csv").exists(), "Requires --full")
    def test_null(self):
        d = pd.read_csv(S / "recalibrated.csv")
        np.testing.assert_allclose(d[d.effect == 0].rate, [0.06, 0.06])
