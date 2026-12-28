"""Exercise the matched practice stream without accessing a checkpoint."""

from hashlib import sha256
from pathlib import Path
import random
import unittest
from unittest.mock import patch

from sss.suites.ascii_school import reader_substeps_row_order as rows
from sss.suites.ascii_school.reader_compose import OMIT, program_set, training


class Permutations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = rows.tables()["practice"]
        cls.requests = training(dict(practice=cls.pairs))

    def test_protocol(self):
        doc = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/SUBSTEPS-ROW-ORDER.md"
        self.assertEqual(sha256(doc.read_bytes()).hexdigest(), rows.PLAN)
        self.assertEqual(rows.ENDS, (159744, 172032, 184320, 196608))
        self.assertEqual(rows.INITIAL, 426)
        self.assertEqual(rows.epoch(147551), 426)
        self.assertEqual(rows.epoch(147552), 427)

    def test_all_streams_across_the_fork_and_both_milestones(self):
        for seed in rows.SEEDS:
            rng = random.Random(seed)
            cursor = rows.COMPOSITION
            count = 0
            while cursor < rows.ENDS[-1]:
                draws = rng.sample(range(2304), 2304)
                if cursor+288 > rows.FORK:
                    for k in range(288):
                        if rows.FORK <= cursor+k < rows.ENDS[-1]:
                            self.assertEqual(rows.indices(seed, cursor+k), tuple(draws[8*k:8*k+8]))
                            count += 1
                cursor += 288
            self.assertEqual(count, 4*rows.STEP)

    def test_matched_partial_pass_and_then_a_new_order(self):
        for seed in rows.SEEDS:
            for offset in (0, 1, 95, 96, 383, 384, rows.STEP-1, rows.STEP):
                t = rows.FORK+offset
                ids = rows.indices(seed, t)
                a, b, c = [rows.present(seed, arm, t, ids) for arm in rows.ARMS]
                self.assertEqual(a, tuple(self.requests[i] for i in ids))
                self.assertEqual(b == c, offset < 96)
                self.assertNotEqual(a, b)
                for i in range(8):
                    old = a[i]
                    for q in (b[i], c[i]):
                        self.assertEqual((old.key, old.ops, old.answer()), (q.key, q.ops, q.answer()))
                        self.assertEqual([old.table[j] for j in old.trace()], [q.table[j] for j in q.trace()])

    def test_same_frame_for_all_keys_and_programs(self):
        base, frames = rows._practice()
        self.assertEqual(len(frames), 172)
        for k, (old, reserved) in enumerate(self.pairs):
            self.assertEqual(len({f[k] for f in frames.values()} | {old, reserved}), len(frames)+2)
            self.assertEqual({r.ops for r in base[36*k:36*k+36]}, set(program_set(False)))
            self.assertNotIn(OMIT, program_set(False))
            for v in frames.values():
                self.assertEqual(sorted(v[k]), sorted(old))

    def test_reject_collisions(self):
        rows0, held = self.pairs[0]
        wrong = [tuple(range(24)), tuple(range(23)), (1,)*24,
                 tuple(rows0.index(row) for row in held)]
        for order in wrong:
            with patch.object(rows, "permutation", return_value=order), self.assertRaises(ValueError):
                rows.layouts(self.pairs)
        with patch.object(rows, "permutation", return_value=tuple(reversed(range(24)))):
            with self.assertRaises(ValueError):
                rows.layouts(self.pairs)

    def test_no_shared_random_draws(self):
        before = random.getstate()
        rows.permutation(7, rows.INITIAL)
        rows.indices(7613, 149000)
        self.assertEqual(before, random.getstate())

    def test_comparable_digests_and_continuity(self):
        receipts = [rows.manifest(7613, arm, rows.ENDS[0]) for arm in rows.ARMS]
        self.assertEqual(len({q["batches"] for q in receipts}), 1)
        self.assertEqual(len({q["layouts"] for q in receipts}), 3)
        a, b, c = receipts
        self.assertEqual(c["requests"], 98304)
        self.assertEqual(c["positions"], 9830400)
        self.assertEqual(a["distinct"], 1)
        self.assertEqual(b["distinct"], 1)
        self.assertEqual(c["distinct"], 44)
        self.assertEqual(b["first"], c["first"])
        next_block = rows.manifest(7613, "varying", rows.ENDS[1])
        self.assertEqual(c["last"], next_block["first"])
        self.assertNotEqual(c["batches"], next_block["batches"])

    def test_invalid_forks(self):
        for seed, cursor in ((7611, rows.FORK), (7612, rows.FORK-1), (7613, rows.ENDS[-1]),
                             (7612.0, rows.FORK), (7612, float(rows.FORK))):
            with self.assertRaises(ValueError):
                rows.indices(seed, cursor)
        ids = rows.indices(7612, rows.FORK)
        for arm, items in (("peek", ids), ("varying", ids[::-1]), ("fixed", ids[:-1]),
                           ("original", tuple(map(float, ids)))):
            with self.assertRaises(ValueError):
                rows.present(7612, arm, rows.FORK, items)
