import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.residual.dense_history import check_horizon, previous_look
from tools.residual.needle_split import run


class Horizon(unittest.TestCase):
    def test_shared_schedule(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            for end in range(1088, 2049, 64):
                self.assertEqual(previous_look(end), 1024)
                check_horizon(end, end != 2048)
                with self.assertRaises(ValueError):
                    check_horizon(end, end == 2048)
                with self.assertRaises(FileNotFoundError):
                    list(run(p, p, end))
            for end in (1088.0, 1089, 2112):
                with self.assertRaisesRegex(ValueError, "Unexpected horizon"):
                    list(run(p, p, end))
