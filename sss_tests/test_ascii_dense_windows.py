import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from sss.suites.ascii_school.dense_windows import windows


class DenseWindows(unittest.TestCase):
    def test_rebuild_and_reject(self):
        source = Path(__file__).parents[1] / "docs/benchmarks/dense256"
        data = windows(source, 256)
        self.assertEqual(len(data["rows"]), 24)
        self.assertEqual(data["rows"][7]["last_frozen"], 429)
        with TemporaryDirectory() as temp:
            p = Path(temp)
            for name in ("skills.csv", "decisions.json", "rounds.csv"):
                shutil.copyfile(source / name, p / name)
            with self.assertRaises(ValueError):
                windows(p)
            with (p / "skills.csv").open("a") as f:
                f.write((source / "skills.csv").read_text().splitlines()[1] + "\n")
            with self.assertRaisesRegex(ValueError, "skill"):
                windows(p, 256)
