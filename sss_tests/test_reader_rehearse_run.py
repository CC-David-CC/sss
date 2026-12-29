"""Short CPU trajectory with the same optimizer, probe and prefix checks."""

from copy import deepcopy
from importlib.util import find_spec
import unittest
from unittest.mock import patch

from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_prevention import rehearsal
from sss.suites.ascii_school.reader_signal import FAMILIAR, NATIVE, coincidences
from sss.suites.ascii_school.reader_substeps import panels


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Trajectory(unittest.TestCase):
    def test_sixteen_steps(self):
        import torch
        from sss_integration import reader_rehearse as r
        from sss_integration.reader_sustain_probe import observe
        from sss_integration.reader_ordered import update
        from sss_integration.structured_horizon import snapshot
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        self.addCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        data = panels()
        seed, device = 7612, "cpu"
        net, opt = r.initialized(seed, True, device, True)
        cases = training(data)
        bank = r.encode(cases, device)
        fit = r.encode(cases[:288], device)
        # Development split names are placeholders. Only practice tables enter the fixture.
        pairs = {s: data["practice"][8+8*i:16+8*i] for i, s in enumerate(("validation", "fresh"))}
        sample = {s: (m, r.aligned(m[-1])) for s, m in r.prepare_sample(pairs).items()}
        extra = rehearsal(seed, data["practice"])["target"]
        fields = tuple(torch.tensor([[pair[i] for pair in b] for b in extra]) for i in (0, 1))
        ids = torch.arange(128).view(-1, 8)
        overlaps = [coincidences([cases[i] for i in batch]) for batch in ids]
        update(net, opt, r.take(bank, ids[-1]), "both")
        parent = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 1}]}, device))
        base = observe(net, opt, sample, fit, device, {})[0]
        base["native"] = {p: {a: {m: v[a][m] for m in NATIVE} for a in FAMILIAR}
                          for p, v in base["native"].items()}
        ref = dict(rows=[dict(base, step=1, offset=0)])
        proof = r.restart(net, opt, bank, ids, fields, "target", device, parent)
        order = tuple(item for item in r.ORDER if item[0] <= 16)
        with patch.multiple(r, START=1, OFFSETS=(0, 8, 16), ORDER=order):
            arm, raw = r.trajectory(net, opt, bank, ids, fields, "target", sample, fit, device,
                                    ref, proof, overlaps, {}, {})
        self.assertEqual([row["step"] for row in arm["rows"]], [1, 9, 17])
        self.assertEqual(arm["prefix_models"][1], proof["model"])
        self.assertEqual(arm["prefix_models"][-1], r.identity(net))
        self.assertEqual([v["applied"] for v in arm["intervals"]], [8, 8])
        self.assertEqual(len(raw), len(order)*96)
        self.assertTrue(set(raw) <= {0, 1})
