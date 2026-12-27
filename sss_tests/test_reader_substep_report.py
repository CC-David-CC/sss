from copy import deepcopy
import json
import unittest

from tools.residual.reader_substeps import aggregates, check_cell, pins


class SubstepReport(unittest.TestCase):
    def test_membership_changes_even_when_counts_match(self):
        previous = {}
        for flags in ([1, 1, 0], [0, 1, 1]):
            row = {"fresh": {"fields": {"26": {"groups": flags}}},
                   "practice": {"fields": {"26": {"groups": [1, 0, 1]}}}}
            aggregates(row, previous)
            self.assertNotIn('"groups"', json.dumps(row))
        self.assertEqual(row["fresh"]["fields"]["26"]["change"], dict(retained=1, lost=1, gained=1))
        self.assertEqual(row["practice"]["fields"]["26"]["change"], dict(retained=2, lost=0, gained=0))
        for flags in ([], [1, True], [2, 0]):
            with self.assertRaisesRegex(ValueError, "membership"):
                aggregates(dict(groups=flags), {})

    def test_pins(self):
        self.assertEqual(pins()[0], "8bf63e4620ab4e5770d10b668e86cea0bc38cbaa62693000005603eda595610e")

    def test_score_consistency(self):
        from sss.evidence_controls import score_groups

        target = [[b"a", b"b", b"c", b"a", b"a"]]*2

        def score(solver):
            common = score_groups(target, target if solver else [[b"x"]*5]*2,
                                  relevant=[(0, 1), (0, 2)], nuisance=[(0, 3), (0, 4)])
            return dict(exact=2*solver, strict=2*solver, stop=2, common=common,
                        edits={k: dict(flips=2*solver*int(i < 2), both=2*solver)
                               for i, k in enumerate(("key", "first", "order", "alternative"))})

        block = score(1)
        block["native"] = [2, 2]
        block["parts"] = dict(row=2, key=2, operation=2, symbol=2, stop_only=0, symbol_only=0, neither=0,
                              exact_right=2, exact_missed=0, pairs={k: dict(symbol_flips=v["flips"], symbol_both=2)
                                                                    for k, v in block["edits"].items()})
        cell = dict(stages=[block]*4, membership=dict(n=2, strict=2),
                    controls={k: score(int(k == "solver")) for k in ("constant", "identity", "solver", "blind", "shifted")},
                    block4=dict(right=2, right_exact=2, missed_exact=0))
        check_cell(cell, 2, True)
        for key in ("neither", "row", "exact_missed"):
            broken = deepcopy(cell)
            broken["stages"][0]["parts"][key] += 1
            with self.assertRaisesRegex(ValueError, "decomposition"):
                check_cell(broken, 2, True)
