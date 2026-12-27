from collections import Counter
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS, order, screen, tables, topology
from sss.suites.ascii_school.reader_ba_long import indices
from sss.suites.ascii_school.reader_compose import KEYS, SINGLE, training, views
from sss.suites.ascii_school.reader_substeps import (
    ENDPOINTS, FIELDS, READINGS, SCHEDULES, SIZES, batches, emitted_key, field, panels, tasks,
)


class Substeps(unittest.TestCase):
    def test_identical_exposure_and_within_task_order(self):
        self.assertEqual(len(READINGS), 24)
        self.assertTrue(set(ENDPOINTS).issubset(READINGS))
        for seed in SEEDS:
            staged, direct, mixed = [batches(seed, schedule, 49152) for schedule in SCHEDULES]
            self.assertEqual(Counter(tasks("staged")), {"V": 12288, "F": 12288, "C": 24576})
            self.assertEqual(staged[:12288], batches(seed, "staged", 12288))
            self.assertEqual([i for _, b in staged[:2304] for i in b], order(seed))
            self.assertEqual([i for _, b in direct for i in b], indices(seed, 49152))
            self.assertEqual(staged[24576:], direct[:24576])
            for name, n in SIZES.items():
                one = [b for t, b in staged if t == name]
                self.assertEqual(one, [b for t, b in mixed if t == name])
                self.assertEqual(sorted(i for b in one[:n//8] for i in b), list(range(n)))
        for args in ((7611, "staged", 12288), (7612, "bad", 12288), (7613, "direct", 6144)):
            with self.assertRaises(ValueError):
                batches(*args)

    def test_unseen_graphs_and_counterfactual_fields(self):
        data = panels()
        self.assertEqual(digest(data), "8bf63e4620ab4e5770d10b668e86cea0bc38cbaa62693000005603eda595610e")
        old = tables()
        self.assertEqual({k: data[k] for k in old}, old)
        for single in (True, False):
            self.assertEqual(training(data, single), training(old, single))
        self.assertEqual(len(data["fresh"]), 48)
        seen = {topology(t) for bank in (old, screen()) for split in bank.values() for t, _ in split}
        conflicts = 0
        for pair in data["fresh"]:
            pin = topology(pair[0])
            self.assertNotIn(pin, seen)
            seen.add(pin)
            self.assertEqual(pin, topology(pair[1]))
            for ops in SINGLE:
                for key in KEYS:
                    group = views(pair, key, ops)
                    original = group["original"]
                    (inputs, y), (x, dest), (z, address) = [field(original, p) for p in FIELDS]
                    self.assertEqual(inputs, original.inputs()[0])
                    self.assertEqual(inputs[:-1], x[:-1])
                    self.assertEqual(inputs[:-1], z[:-1])
                    self.assertEqual(dest[0], pair[0][original.trace()[0]][2])
                    self.assertEqual(emitted_key(*y, 26), emitted_key(*address, 30))
                    self.assertEqual(address[0], original.answer()-14)
                    conflicts += dest != address
                    for p in FIELDS:
                        for name, req in group.items():
                            self.assertEqual(field(req, p)[1] == field(original, p)[1],
                                             name in ("original", "order", "alternative"))
        self.assertEqual(conflicts, 1072)

    def test_no_corrected_free_key(self):
        self.assertIsNone(emitted_key(14, 26, 26))
        self.assertIsNone(emitted_key(13, 27, 26))
        self.assertIsNone(emitted_key(12, 27, 30))
        self.assertEqual(emitted_key(14, 27, 26), 0)
        with self.assertRaises(ValueError):
            emitted_key(0, 27, 29)
