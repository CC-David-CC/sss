"""Small CPU-only tests of the diagnostic, independent of trained weights."""

import unittest

import torch

from sss.suites.ascii_school.equality_controls import panel
from .ascii_school_cuda import Small
from .equality_controls import interventions, measure


class EqualityAdapter(unittest.TestCase):
    def test_unchanged_sham_and_single_edit(self):
        families = panel("development")
        x = interventions(families)
        self.assertEqual(x.tolist(), [list(p) for f in families for p in f])
        with self.assertRaises(ValueError):
            interventions([(families[0][0],)*4])

    def test_constant_output_is_detectable(self):
        net = Small(2, 32, 64, 1, 1, 4, 2).eval()
        net.eval_dtype = torch.float32
        with torch.no_grad():
            net.embed.weight.zero_()
        data = measure(net, panel("development"))
        self.assertFalse(net.layers[-1]._forward_hooks)
        self.assertEqual((data["yes"], data["no"]), (0, 0))
        self.assertEqual(data["generated"]["distinct"], 1)
        self.assertEqual(len(data["passes"]), 3)
        for s in data["passes"]:
            self.assertEqual((s["ties"], s["preferred"], s["first"]["constant"]), (48, 0, 12))
            self.assertEqual(s["relevant_distance"], 0)
            self.assertEqual(s["nuisance_distance"], 0)


class SharedBehavior(unittest.TestCase):
    def test_sequence_and_packet_probe_match_shared_scorer(self):
        from sss.evidence_controls import score_groups
        from sss.suites.ascii_school.structured_teaching import (
            NUISANCE, RELEVANT, STOP, panels,
        )
        from .structured_probe import behavior

        names = ("original", *RELEVANT, *NUISANCE)
        groups = panels(24, 24)["validation"]
        targets = {k: torch.tensor([[g[k].value, STOP] for g in groups]) for k in names}

        def pack(values):
            return [[bytes(values[k][i].tolist()) for k in names] for i in range(len(groups))]

        def compare(out):
            measured = behavior(out, targets)
            common = score_groups(pack(targets), pack(out),
                                  relevant=[(0, names.index(k)) for k in RELEVANT],
                                  nuisance=[(0, names.index(k)) for k in NUISANCE])
            self.assertEqual(common["complete"], measured["groups"])
            self.assertEqual(common["exact"], measured["exact"] +
                             sum(v["correct"] for v in measured["edits"].values()))
            for kind, subset in (("relevant", RELEVANT), ("nuisance", NUISANCE)):
                for key in ("both", "flips"):
                    self.assertEqual(common[kind][key], sum(measured["edits"][k][key] for k in subset))

        compare(targets)
        compare({k: targets["original"] for k in names})
        changed = {k: v.clone() for k, v in targets.items()}
        changed["original"][::3, 1] = 0  # right payload, missing stop
        changed["key"][1::2] = targets["original"][1::2]
        changed["ids"][::4] = targets["needed"][::4]
        compare(changed)
