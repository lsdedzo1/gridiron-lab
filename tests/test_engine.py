"""Exercise the native boundary in a separate process."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out/alumni"


@unittest.skipUnless((OUT / "plays.so").exists(), "Run python run.py alumni first")
class NativeTests(unittest.TestCase):
    def engine(self, code):
        subprocess.run(
            [
                sys.executable,
                "-c",
                f"import sys; sys.path.insert(0,{str(ROOT / 'alumni')!r}); import numpy as np; from engine import play,base\n"
                + code,
            ],
            cwd=OUT,
            check=True,
        )

    def test_seed_repeats(self):
        self.engine("""
x = np.zeros(128)
inputs = base(x,x)
first = play(inputs,17)
assert first.shape == (128,5)
assert np.all(first >= 0)
assert np.array_equal(first, play(inputs,17))
""")

    def test_bad_shape(self):
        self.engine("""
with np.testing.assert_raises(ValueError):
    play(np.zeros((14,7)), 1)
""")
