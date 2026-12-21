import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.residual.dense_history import check_horizon, previous_look
from tools.residual.needle_split import run


class Horizon(unittest.TestCase):
    def test_shared_schedule(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            for end in range(1088, 4097, 64):
                self.assertEqual(previous_look(end), 1024 if end <= 2048 else 2048)
                check_horizon(end, end not in (2048, 4096))
                with self.assertRaises(ValueError):
                    check_horizon(end, end in (2048, 4096))
                with self.assertRaises(FileNotFoundError):
                    list(run(p, p, end))
            for end in (1088.0, 1089, 4160):
                with self.assertRaisesRegex(ValueError, "Unexpected horizon"):
                    list(run(p, p, end))
