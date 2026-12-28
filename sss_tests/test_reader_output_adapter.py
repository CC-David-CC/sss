"""Exercise frozen swaps on practice-only miniature readers."""

from copy import deepcopy
from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class OutputAdapter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss.suites.ascii_school.reader_substeps import panels
        from sss_integration.reader_key_panel import diagnose
        from sss_integration.reader_substeps import initialized
        from sss_integration.reader_substeps_eval import prepare_tests, probe
        from sss_integration.reader_switch_probe import prepare_sample

        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        parent, _ = initialized(7612, True, "cpu", True)
        parent.eval().requires_grad_(False)
        child = deepcopy(parent)
        # Keep a common body except for the tied input matrix, with a different readout.
        child.token.weight.copy_(child.token.weight.roll(1, dims=0))
        cls.nets = dict(P=parent, C=child)
        data = {"practice": panels()["practice"][:2]}
        cls.sample = prepare_sample(data)
        prepared = prepare_tests(data)
        cls.frozen, cls.masks = {}, {}
        for name, net in cls.nets.items():
            ref = probe(net, prepared, "cpu", True)["practice"]
            result, masks = diagnose(net, "cpu", data["practice"], *(p["practice"] for p in prepared), ref)
            cls.frozen[name] = dict(scores=dict(practice=result))
            cls.masks[name] = dict(practice=masks)

    def test_crossed_stop_embeds_choice_in_body(self):
        import torch
        from torch.nn import functional as F
        from sss_integration.reader_output import Readout

        body, donor = self.nets.values()
        x = self.sample["practice"][1][:32]
        with torch.inference_mode():
            cross = Readout(body, donor)
            first = cross(x)[-1][0]
            own = body(x)[-1][0]
            self.assertTrue(torch.equal(first, own.roll(1, -1)))
            previous = first[:, 0].argmax(-1)
            stop = cross(x, previous=previous)[-1][0]
            state = body(x, previous=previous)[-1][-1]
            expected = F.linear(donor.norm(state[:, 98:]), donor.token.weight)
            self.assertTrue(torch.equal(stop, expected))
            self.assertFalse(torch.equal(stop, donor(x, previous=previous)[-1][0]))
            self.assertEqual(cross.calls, 2)

    def test_full_census_and_matched_paths(self):
        from unittest.mock import patch
        from sss_integration.dnpa_probe import identity
        from sss_integration.reader_output import check_memberships, measure, readout_id
        from sss_integration.reader_switch_probe import panel
        import torch

        original = [identity(n) for n in self.nets.values()]
        with patch("sss.suites.ascii_school.reader_output.SPLITS", ("practice",)):
            cells = measure(self.nets, self.sample, "cpu", self.frozen, self.masks)
        self.assertEqual(tuple(cells), ("PP", "PC", "CC", "CP"))
        self.assertEqual([identity(n) for n in self.nets.values()], original)
        for name, cell in cells.items():
            self.assertEqual(cell["body"], identity(self.nets[name[0]]))
            self.assertEqual(cell["readout"], readout_id(self.nets[name[1]]))
            scores = cell["scores"]["practice"]
            for p, rec in scores["programs"].items():
                for mode, arm in rec["arms"].items():
                    if name[0] == name[1]:
                        self.assertNotIn("change", arm)
                        continue
                    base = cells[name[0]*2]["scores"]["practice"]["programs"][p]["arms"][mode]
                    for label, field in (("original", "both"), ("strict", "path_strict")):
                        delta = arm["change"][label]
                        self.assertEqual(delta["kept"]+delta["lost"], base[field])
                        self.assertEqual(delta["kept"]+delta["gained"], arm[field])
        with torch.inference_mode():
            _, flags = panel(self.nets["P"], self.sample["practice"], "cpu", None)
        bad = deepcopy(self.masks["P"])
        bad["practice"]["BA"]["self_keys"]["original"][0] ^= 1
        with self.assertRaisesRegex(ValueError, "membership"):
            check_memberships(dict(practice=flags), bad)
