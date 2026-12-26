"""CPU-only fixtures. No trained weights or held-out examples."""

from copy import deepcopy
import unittest

import torch

from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .dnpa_probe import identity
from .reader_ba_symbols import VIEWS, breakdown, panel
from .reader_compose import Composer
from .reader_compose_eval import evaluate, prepare, score


class SymbolTest(unittest.TestCase):
    def test_disjoint_hits_and_changes(self):
        a, b = PAYLOAD, PAYLOAD+1
        y = torch.tensor([[[k, STOP] for k in (a, b, b, a, a, b)]]*4)
        out = y.clone()
        out[:, 0] = torch.tensor([[a, STOP], [a, a], [b, STOP], [b, a]])
        # Only the second, only the first, neither, both. A wrong-to-wrong
        # ending change must count even though both stop checks fail.
        out[:, 1] = torch.tensor([[a, b], [b, a], [b, STOP], [a, b]])
        report = breakdown(y, out, VIEWS)
        self.assertEqual(report["views"]["original"], dict(n=4, symbol=2, stop=2, both=1,
                                                          symbol_only=1, stop_only=1, neither=1))
        self.assertEqual(report["edits"]["key"],
                         dict(n=4, symbol_flips=2, second_flips=2, response_flips=3, changed_both=1,
                              changed_symbol_only=1, changed_second_only=1, unchanged=1, both_stops=1,
                              flips_both_stops=0, both_symbols=1, both_exact=0))
        self.assertEqual(report["edits"]["order"]["both_symbols"], 2)
        self.assertEqual(report["edits"]["order"]["symbol_flips"], 2)
        self.assertEqual(report["edits"]["order"]["changed_symbol_only"], 1)
        native, _ = score(y, out, VIEWS)
        for k, v in report["edits"].items():
            self.assertEqual(native["edits"][k], dict(both=v["both_exact"], flips=v["response_flips"]))
        for col in (1, 3, 4):
            bad = y.clone()
            bad[0, col, 0] = b if col != 1 else a
            with self.assertRaisesRegex(ValueError, "oracle contrast"):
                breakdown(bad, out, VIEWS)
        with self.assertRaisesRegex(ValueError, "two-token"):
            breakdown(y[:, :, :1], out, VIEWS)

    def test_matched_free_calls(self):
        data = prepare({"practice": tables()["practice"][:2]}, False)
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(7613)
            for packet in (True, False):
                net = Composer(packet, 32, 64, 4, 8).eval().requires_grad_(False)
                expected = evaluate(net, data, "cpu", trace_dependency=True)["practice"]
                initial, rng = identity(net), torch.get_rng_state()
                report = panel(net, data["practice"], expected)
                self.assertEqual(report["model"], initial)
                self.assertTrue(torch.equal(rng, torch.get_rng_state()))
                for name, n in (("familiar", 72), ("omitted", 24)):
                    cells = report["cells"][name]
                    part = expected["cells"][name]
                    self.assertEqual(set(cells), {"2", "4", "6", "8", *part["controls"]})
                    for k, metrics in cells.items():
                        self.assertNotIn("groups", metrics)
                        for counts in metrics["views"].values():
                            self.assertEqual(sum(counts[z] for z in ("both", "symbol_only", "stop_only", "neither")), n)
                        for e, p in metrics["edits"].items():
                            if k == "solver":
                                self.assertEqual(p["both_symbols"], n)
                                self.assertEqual(p["symbol_flips"], 0 if e in ("order", "alternative") else n)
                            if k in ("blind", "constant"):
                                self.assertEqual(p["symbol_flips"], 0)
                            self.assertEqual(p["response_flips"]+p["unchanged"], n)
                            self.assertEqual(p["changed_symbol_only"]+p["changed_both"], p["symbol_flips"])
                for field in ("groups", "controls", "stages"):
                    bad = deepcopy(expected)
                    d = bad["cells"]["omitted"]
                    if field == "groups":
                        d[field][0] ^= 1
                    elif field == "controls":
                        d[field]["shifted"]["exact"] += 1
                    else:
                        d[field][0]["edits"]["first"]["flips"] += 1
                    with self.assertRaisesRegex(ValueError, "Native replay mismatch"):
                        panel(net, data["practice"], bad)
                net.train()
                with self.assertRaisesRegex(ValueError, "Unfrozen"):
                    panel(net, data["practice"], expected)
