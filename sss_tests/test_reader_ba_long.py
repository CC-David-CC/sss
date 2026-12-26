from random import Random
import unittest

from sss.suites.ascii_school.reader_ba_long import ARMS, BLOCKS, SEEDS, indices, schedule
from sss.suites.ascii_school.reader_ordered import order
from tools.residual.reader_ordered import schedule as original


class Locked(unittest.TestCase):
    def test_cohort(self):
        self.assertEqual(schedule(), original(8))
        self.assertEqual(set(schedule()), {(s, a) for s in SEEDS for a in ARMS})
        self.assertEqual(len(set(schedule())), 24)
        self.assertEqual([b[-1] for b in BLOCKS.values()], [12288, 24576, 36864, 49152])
        for start, probes in BLOCKS.items():
            self.assertEqual((start, *probes), tuple(sorted({start, *probes})))
        for args in ((7611, 12288), (7612, 12287)):
            with self.assertRaises(ValueError):
                indices(*args)

    def test_partial_epochs(self):
        for seed in SEEDS:
            rng = Random(seed)
            draws = [i for _ in range(171) for i in rng.sample(range(2304), 2304)]
            self.assertEqual(draws[:18432], order(seed))
            for stop in (*BLOCKS, 49152):
                self.assertEqual(indices(seed, stop), draws[:8*stop])


class IndependentAudit(unittest.TestCase):
    def test_exposure_and_chain(self):
        from copy import deepcopy
        from hashlib import sha256
        from pathlib import Path

        from sss.records import digest
        from sss.suites.ascii_school.reader_address import tables
        from sss.suites.ascii_school.reader_ba_long import REFERENCE
        from tools.residual.reader_ba_long import audit_block, census, check, load, replay

        folder = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        paths = [folder/f"BA{x}.jsonl" for x in ("2", "-rotation4", "-rotation6", "-rotation8")]
        self.assertEqual(sha256(b"".join(p.read_bytes() for p in paths)).hexdigest(), REFERENCE)
        original = [r for path in paths for r in load(path)]
        parent = original[0]
        data = tables()
        dimensions = census(data, "BA")
        plan = replay(data, 7612, 2304)
        prefix, pin, overlap = plan
        self.assertEqual(prefix, digest(order(7612)))
        self.assertEqual(pin, digest(indices(7612, 12288)))
        # Test the audit schema using historical zero-strict panels only.
        steps = BLOCKS[2304]
        fake = deepcopy(parent)
        fake.update(split_s=1, restore_s=1, boundary_s=1, elapsed=500.)
        fake["design"].update(parent=parent["sha256"], root=parent["sha256"], start=2304,
                              boundary=parent["rows"][-1]["model"], order=pin,
                              steps=list(steps), tokens=(12288-2304)*800)
        fake["design"]["restart"].update(split=2305, step=2306)
        fake["rows"] = []
        for i, step in enumerate(steps):
            row = deepcopy(parent["rows"][-1])
            row.update(step=step, train_s=i+1., elapsed=2*i+2., probe_s=.25)
            row["interval"][3:8] = overlap[i]
            if not i:
                for split in row["scores"].values():
                    for part in split["cells"].values():
                        del part["change"]
            fake["rows"].append(row)
        check(fake, parent, 2304, plan, dimensions)
        for k in ("order", "parent", "root", "boundary"):
            bad = deepcopy(fake)
            bad["design"][k] = "0"*64
            with self.assertRaises(ValueError):
                check(bad, parent, 2304, plan, dimensions)
        fake["rows"][1]["interval"][3] += .005
        with self.assertRaises(ValueError):
            check(fake, parent, 2304, plan, dimensions)
        with self.assertRaises(ValueError):
            audit_block(original, [fake], 2304)
