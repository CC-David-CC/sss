from unittest import TestCase
from unittest.mock import patch

from sss.records import digest
from sss.suites.ascii_school.reader_chain import reference
from sss.suites.ascii_school.reader_fanout_fresh import PANEL, panel
from sss.suites.ascii_school.reader_relay import fresh, items
from .reader_fanout_fresh import collect


class Fresh(TestCase):
    def test_binding(self):
        bank = items(panel())
        self.assertEqual(digest([v.tokens() for v in bank.values()]), PANEL)
        with self.assertRaises(ValueError):
            collect(None, items(fresh()))

        def oracle(net, group, batch):
            self.assertEqual(batch, 16)
            return reference(group), {}, {}, dict(calls=len(group))

        with patch("sss_integration.reader_fanout_fresh.read", side_effect=oracle):
            r = collect(None, bank)
        self.assertEqual([s["exact"] for s in r["calls"].values()], [2304, 2304])
        self.assertEqual(r["responses"], digest(list(reference(bank).values())))
