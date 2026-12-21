import csv
import tempfile
import unittest
from pathlib import Path

from .replay_comparison import compare, index


class Match(unittest.TestCase):
    def test_history(self):
        root = Path(__file__).resolve().parents[2] / "docs/residual/equal-pairs"
        with (root / "paired.csv").open() as f:
            self.assertEqual(
                list(csv.DictReader(f)),
                [{k: str(v) for k, v in row.items()} for row in compare(root)],
            )

    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "input.csv"
            path.write_text("seed,arm,updates\n4201,P,0\n4201,P,0\n")
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                index(path)
