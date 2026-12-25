"""Exercise validation, native rules, the optimizer, and output isolation."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.sparse import csr_matrix

import run
from sacks.inputs import load
from sacks.solver import make_solver


class Guards(unittest.TestCase):
    def test_engine_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "test"
            subprocess.run(
                [
                    "g++",
                    "-std=c++17",
                    Path(__file__).with_name("turnover.cpp"),
                    "-o",
                    exe,
                ],
                check=True,
            )
            subprocess.run([exe], check=True)

    def test_detect_unmasked_outcomes(self):
        from io import StringIO

        with self.assertRaisesRegex(ValueError, "masked"):
            load(StringIO("season,sack\n2022,1\n"))

    def test_bad_labels(self):
        from io import StringIO

        with self.assertRaisesRegex(ValueError, "binary"):
            load(StringIO("season,sack\n2019,3\n"))

    def test_solver_reuse(self):
        design = csr_matrix([[1, -1], [1, 0], [1, 0], [1, 1]], dtype=float)
        solve = make_solver(design, np.ones(2))
        response = np.array([0.0, 0.0, 1.0, 1.0])
        beta = solve(response)
        self.assertGreater(beta[1], 0)
        np.testing.assert_allclose(solve(1 - response), -beta, atol=1e-5)

    def test_preserve_unrelated_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage = root / "tmp"
            stage.mkdir()
            out = root / "products"
            out.mkdir()
            keep = out / "notes.txt"
            keep.write_text("private")
            (stage / "extended.csv").touch()
            run.publish(stage, out, root / "inputs")
            (stage / "short.csv").touch()
            run.publish(stage, out, root / "inputs")
            self.assertFalse((out / "extended.csv").exists())
            self.assertTrue((out / "short.csv").exists())
            self.assertEqual(keep.read_text(), "private")

    def test_failed_run_preserves_previous_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data/sacks").mkdir(parents=True)
            out = root / "out/sacks"
            out.mkdir(parents=True)
            (out / "fit.csv").write_text("prior")
            with (
                patch.object(run, "ROOT", root),
                patch.object(sys, "argv", ["run.py", "sacks"]),
                patch.object(run, "run_stages", side_effect=RuntimeError("failure")),
            ):
                with self.assertRaisesRegex(RuntimeError, "failure"):
                    run.main()
            self.assertEqual((out / "fit.csv").read_text(), "prior")
