"""E6 training adapter checks. Synthetic CPU data and a disposable reader only."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.ledger import put
from sss.suites.ascii_school.learned.sizes import bank_identity, geometry
from ..dnpa_probe import identity
from ..structured_horizon import full_match
from .reader_segment import (admission, advance_block, artifact, checked_file, count_forwards,
                             evaluate, read_seal, released, restore_reader, save_reader)
from .size_pilot import initialize, prepare


def no_op(*_):
    pass


class SegmentedReader(unittest.TestCase):
    def test_actual_3m_trajectory(self):
        # This two-update test cannot create a valid run or populate a comparison.
        torch.set_num_threads(1)
        controls = dict(bank=bank_identity(), fixture=True)
        banks, _ = prepare(controls)
        order = [("V", tuple(range(8))), ("F", tuple(range(8, 16)))]
        parts = [dict(start=j, end=j+1, task=t, units=digest(order[j:j+1]))
                 for j, (t, _) in enumerate(order)]

        def run(r, opt, part):
            return advance_block(r, opt, banks, order, part, "cpu", False, no_op, no_op)

        with TemporaryDirectory() as folder:
            root = Path(folder)
            reader, opt = initialize("3M", 7612, "cpu")
            initial = identity(reader)
            first = run(reader, opt, parts[0])
            self.assertEqual(first["examples"], 8)
            pin, row = save_reader(root, reader, opt, controls, parts[0], first, None, "cpu")
            self.assertNotEqual(initial, row["model"])
            path = root/"reader.pt"
            uninterrupted = run(reader, opt, parts[1])
            rng = torch.get_rng_state()
            replay, state = initialize("3M", 7612, "cpu")
            restored, _ = restore_reader(path, pin, replay, state, controls, parts[0],
                                         "cpu", row["model"])
            self.assertEqual(restored, row)
            resumed = run(replay, state, parts[1])
            self.assertEqual(uninterrupted["mean"], resumed["mean"])
            self.assertEqual(identity(reader), identity(replay))
            self.assertTrue(full_match(opt.state_dict(), state.state_dict()))
            self.assertTrue(torch.equal(torch.get_rng_state(), rng))
            with self.assertRaisesRegex(ValueError, "REPLAY_MISMATCH"):
                restore_reader(path, pin, replay, state, controls, parts[1], "cpu", row["model"])
            with self.assertRaises(FileExistsError):
                save_reader(root, reader, opt, controls, parts[1], resumed, None, "cpu")
            self.assertEqual(file_sha256(path), pin)

    def test_guard_precedes_training_read(self):
        def deny():
            raise ValueError("Allocation withdrawn")

        batch = [("C", tuple(range(8)))]
        part = dict(start=0, end=1, task="C", units=digest(batch))
        with self.assertRaisesRegex(ValueError, "Allocation withdrawn"):
            advance_block(None, None, None, batch, part, "cpu", False, deny, no_op)
        with self.assertRaisesRegex(ValueError, "Changed training"):
            advance_block(None, None, None, [("V", tuple(range(8)))], part, "cpu", False, deny, no_op)

    def test_probe_hooks_released_on_failure(self):
        net = torch.nn.Linear(4, 1)
        t = torch.ones(8, 4)
        with self.assertRaisesRegex(ValueError, "stopped"):
            with count_forwards(net, no_op) as usage:
                net(t)
                net(t[:2])
                raise ValueError("stopped")
        net(t)
        self.assertEqual(dict(usage), dict(rows=10, forwards=2))
        for arm in ("direct", "p4_fields", "staged"):
            self.assertEqual(evaluate(net, {}, dict(arm=arm, end=30720), "cpu", no_op), (None, {}))

    def test_seal_requires_released_writer(self):
        record = dict(arm="fixture")
        rid = digest(record)
        with TemporaryDirectory() as folder:
            root = Path(folder)/rid
            root.mkdir()
            path = root/"complete.json"
            meta = dict(status="COMPLETE", code="a"*64, identity=record, run_id=rid,
                        owner="cpu", allocation="fixture")
            pin = put(path, meta)
            self.assertEqual(read_seal(path, pin), meta)
            with self.assertRaisesRegex(ValueError, "Unknown writer"):
                released(root, meta)
            event = dict(code="a"*64, record=record, run_id=rid, owner="cpu", allocation="fixture")
            put(root/"lease-000000.json", dict(status="ACTIVE", **event))
            with self.assertRaisesRegex(ValueError, "Active"):
                released(root, meta)
            put(root/"lease-000001.json", dict(status="RELEASED", **event))
            self.assertEqual(released(root, meta), digest(dict(status="RELEASED", **event)))
            with self.assertRaisesRegex(ValueError, "different writer"):
                released(root, dict(meta, owner="other"))
            with self.assertRaisesRegex(ValueError, "Unexpected child"):
                artifact(path, dict(meta, attempt="attempt-../../x"))
            with self.assertRaisesRegex(ValueError, "damaged"):
                checked_file(path, "0"*64)
            link = root/"latest"
            link.symlink_to(path)
            with self.assertRaises(ValueError):
                read_seal(link, pin)

    def test_pilot_grant_cannot_extend_to_training(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            controls = dict(profile="3M", code="a"*64, geometry=geometry("3M"))
            cost = dict(measured_reserved_B=120_000_000, pilot_save_B=37_000_000,
                        measured_host_peak_B=180_000_000)
            grant = dict(run_id="fixture", start=10, until=200, purpose="E6-reader",
                         max_interval_s=180, code="a"*64, profile="3M", pipeline_checked=True,
                         pilot_only=False, max_parameters=3_000_000, volume=folder, reserve_gpu=1,
                         fraction=.5, staging=140_000_000, host_allowance_B=500_000_000)

            def check(item):
                admission(item, "fixture", controls, cost, root, 800_000_000, 1_000_000_000)

            check(grant)
            for field, value in (("profile", "100M"), ("purpose", "E6-cost"), ("pilot_only", True),
                                 ("fraction", .08), ("staging", 1000), ("max_interval_s", float("inf")),
                                 ("host_allowance_B", 1000), ("pipeline_checked", False)):
                with self.subTest(field=field), self.assertRaises(ValueError):
                    check(dict(grant, **{field: value}))
