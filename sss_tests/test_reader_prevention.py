"""Check the separate practice bank without using the training adapter."""

from collections import Counter, defaultdict
from pathlib import Path
import re
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_prevention import (
    ARMS, OFFSETS, applied, contrasts, history_grid, lag_contrasts, rehearsal, source,
)
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.structured_teaching import ASK, PAYLOAD, STOP

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


class Prevention(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = panels()

    def test_paired_single_requests(self):
        pool = {tuple(v for row in t for v in row) for t, _ in self.data["practice"]}
        for seed in SEEDS:
            pins, _, _, _, batches, banks = source(ROOT, seed, self.data)
            self.assertEqual(len(batches), 128)
            self.assertEqual(pins["field_examples"]*100, pins["field_tokens"])
            self.assertEqual(pins["fields"], {m: digest(bank) for m, bank in banks.items()})
            self.assertEqual(banks, rehearsal(seed, self.data["practice"]))
            seen = defaultdict(set)
            labels = Counter()
            for a, b in zip(banks["target"], banks["swap"], strict=True):
                self.assertEqual(Counter(y for _, y in a), Counter(y for _, y in b))
                self.assertEqual(Counter(x[-1] for x, _ in a), {ASK: 4, 30: 4})
                self.assertEqual(len({x[2:-1] for x, _ in a}), 8)
                for (x, y), (z, w) in zip(a, b, strict=True):
                    self.assertEqual(x[:-1], z[:-1])
                    self.assertEqual(len(x), 99)
                    self.assertEqual((x[-1], z[-1]), (30, ASK) if x[1] == 13 else (ASK, 30))
                    table = x[2:-1]
                    self.assertIn(table, pool)
                    seen[table].add(x[:2])
                    value, = (table[j+3] for j in range(0, 96, 4) if table[j:j+2] == x[:2])
                    for t, result in ((x, y), (z, w)):
                        self.assertEqual(result, (value-PAYLOAD if t[-1] == 30 else value, STOP))
                    labels[y[0]] += 1
            self.assertEqual(len(labels), 24)
            self.assertEqual(set(labels.values()), {5, 6})
            self.assertEqual(set(seen), pool)
            self.assertEqual(Counter(next(iter(s))[1] for s in seen.values()), {12: 32, 13: 32})
            for requests in seen.values():
                self.assertEqual((len(requests), len({op for key, op in requests})), (2, 1))

    def test_reject_wrong_bank(self):
        practice = self.data["practice"]
        for seed, data in ((7615, practice), (7612, practice[:-1]), (7612, practice[:1]*64)):
            with self.assertRaises(ValueError):
                rehearsal(seed, data)

    def test_windows_and_pairs(self):
        self.assertEqual(OFFSETS, (0, 1, 8, 16, 32, 48, 64, 128))
        for name, start in zip(ARMS, (None, 1, 17, 1, 17), strict=True):
            steps = [t for t in range(1, 129) if applied(name, t)]
            self.assertEqual(steps, [] if start is None else list(range(start, start+16)))
        for items, n in ((contrasts(), 1120), (lag_contrasts(), 84), (history_grid(), 70)):
            self.assertEqual(len({tuple(r.values()) for r in items}), n)
        for row in lag_contrasts():
            self.assertEqual(row["before_offset"]-16, row["after_offset"]-32)
        for args in (("other", 8), ("early", 0), ("late", 129), ("sham", True)):
            with self.assertRaises(ValueError):
                applied(*args)

    def test_plan_links(self):
        doc = ROOT.parents[1]/"SUBSTEPS-PREVENTION.md"
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            self.assertTrue((doc.parent/link).is_file(), link)
