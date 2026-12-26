import unittest

from sss.suites.ascii_school.reader_relay import fresh, items
from .dnpa_probe import identity
from .reader_relay import collect
from .structured_teaching import Learner


class Relay(unittest.TestCase):
    def test_cache_and_identity(self):
        bank = items(fresh())
        reader = Learner(True, 16, 32, 2, 8).eval()
        pin = identity(reader)
        with self.assertRaises(ValueError):
            collect(reader, dict(list(bank.items())[:-1]))
        r = collect(reader, bank)
        self.assertEqual(identity(reader), pin)
        self.assertEqual(len(r["private_cache"]), 4608)
        self.assertEqual(set(r["calls"]), {"original", "recoded"})
        for row in r["calls"].values():
            self.assertEqual(row["calls"], 2304)
            self.assertEqual(len(row["stages"]), 4)
