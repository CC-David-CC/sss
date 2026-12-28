"""Verify scope, paired gains and charges for complete rotation cohorts."""

import unittest
from unittest.mock import patch

from sss.suites.ascii_school.reader_substeps_order_retention import blocks
from tools.residual.reader_substeps_order_cost import capture, cost, name
from tools.residual.reader_substeps_order_replay import bindings, observations
from tools.residual.reader_substeps_order_time import costs, measured, turnover
from .test_reader_substep_order_replay import example


def timed():
    paths, private, public = example()
    clocks = []
    for block in blocks():
        chain = public[block[:3]]
        run = chain[2 if block[-1] == 61440 else 3]
        run.update(archive=dict(sha256=run["sha256"], seconds=2.5, size=365123456),
                   setup_s=.125, boundary_s=0., restore_s=0., split_s=.125, save_s=1., elapsed=3.)
        run["rows"][-1].update(probe_s=.5, train_s=1.)
        text = ("2026-12-27T23:59:58.000000000Z\n"
                f'Verified {name(block)} {run["sha256"]} 365123456 2.5 3 1 0\n'
                "2026-12-28T00:00:02.000000000Z\n")
        clocks.append(capture(text, block, continuation=True))
    with patch("tools.residual.reader_substeps_order_replay.read", side_effect=private.__getitem__):
        proof = observations(bindings(public), paths)
    return public, clocks, proof


class FollowupClock(unittest.TestCase):
    def test_charge_only_new_runs(self):
        public, clocks, proof = timed()
        results = costs(public, clocks, proof)
        self.assertEqual(results["times"].count("|24576.00|"), 24)
        self.assertEqual(results["survival"].count("|1|2.000|8.000|0.50000|0.12500|"), 24)
        for chain in public.values():
            chain.pop()
        self.assertEqual(set(costs(public, clocks[:12])), {"times", "rates"})
        with self.assertRaises(ValueError):
            costs(public, clocks[:12], proof)

    def test_no_change_to_prior_scope(self):
        public, clocks, _ = timed()
        first = public[blocks()[0][:3]][2]
        with self.assertRaises(ValueError):
            cost(first, clocks[0])
        for rows in (clocks[:11], clocks[::-1], clocks[:12]*2):
            with self.assertRaises(ValueError):
                measured(rows)
        clocks[0]["wall_ns"] = 500000000
        with self.assertRaises(ValueError):
            costs(public, clocks)

    def test_gains_and_losses(self):
        previous = dict(membership=dict(n=16, strict=8))
        current = dict(membership=dict(n=16, strict=6), change=dict(retained=5, gained=1, lost=3))
        self.assertEqual(turnover(current, previous, 2., 4.),
                         (5, 1, 3, "2.50000", "0.50000", "1.50000", "1.25000", "0.25000", "0.75000"))
        current["change"]["lost"] = 2
        with self.assertRaises(ValueError):
            turnover(current, previous, 2., 4.)
