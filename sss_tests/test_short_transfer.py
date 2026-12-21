import unittest
from unittest.mock import Mock

from tools.residual.short_transfer import timing


class ShortTransferTest(unittest.TestCase):
    def test_attempts(self):
        def parse(raw):
            log = Mock()
            log.read_text.return_value = raw
            return timing(log)

        complete = "START 4201-stay 10\nMETRIC {}\nDONE 4201-stay 50\n"
        self.assertEqual(parse(complete), {"4201-stay": 40})
        for bad in (
            complete * 2,
            "START a 1",
            "DONE a 2",
            "START a 1\nDONE b 2",
            "START a 1\nSTART b 2",
            "START a 2\nDONE a 1",
        ):
            with self.subTest(log=bad), self.assertRaises(ValueError):
                parse(bad)
