from copy import deepcopy
import json
import unittest

from sss.records import file_sha256
from tools.residual.reader_substeps_prefix_clock import ROOT, prefix, summary, timestamp


class PrefixClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = prefix()
        path = ROOT/"p4-prefix-clock.json"
        cls.records = json.loads(path.read_bytes())

    def test_parallel_overlap_and_waits(self):
        self.assertEqual(file_sha256(ROOT/"p4-prefix-clock.json"),
                         "42b4f88f5a2140516037a1c2331072cb33043d83b320537cae32ca1a1a340de7")
        sections = summary(self.blocks, self.records)
        doc = (ROOT/"P4-PREFIX-CLOCK.md").read_text()
        for section in sections.values():
            self.assertIn(section, doc)
        self.assertIn("|49152|117|1364|1378|1389|1477|22386|", sections["waves"])
        self.assertEqual(len(sections["cost"].splitlines()), 11)

    def test_swapped_changed_or_missing_clock(self):
        for kind in ("seed", "missing", "anchor", "early", "transfer", "order"):
            rows = deepcopy(self.records)
            one = rows[-1]["times"][0]
            if kind == "seed":
                rows[0]["pins"].reverse()
            elif kind == "missing":
                rows.pop(5)
            elif kind == "anchor":
                rows[0]["times"][0][0] += 1
            elif kind == "early":
                one[1] = one[0]+1
            elif kind == "transfer":
                one[-1] = one[-2]
            else:
                one[0] = 0
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                summary(self.blocks, rows)

    def test_utc_including_noon(self):
        self.assertEqual(timestamp("Sun Dec 27 12:00:00 PM UTC 2026") -
                         timestamp("Sun Dec 27 11:59:58 AM UTC 2026"), 2)
