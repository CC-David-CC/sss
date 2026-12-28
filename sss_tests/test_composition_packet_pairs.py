"""Synthetic E4 checks. Neither a stored model nor the blind panel is needed."""

from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.suites.ascii_school.learned.comparisons import ScoreRow
from sss_tests.test_composition_actions import saved
from sss_tests.test_composition_instructions import fixture
from tools.residual.learned.online import PAYLOADS, READ
from tools.residual.learned.packet_pairs import EDITS, audit_change, eligible_folders, matched, render


@lru_cache(maxsize=4)
def rows(miss=-1):
    episodes, desc, events = fixture(False)
    ba = [i for i, (gid, _) in enumerate(desc) if gid[2] == "BA"]
    if miss >= 0:
        events[6*ba[miss]+1][-1][7] = -1
    raw = saved(episodes, desc, events)
    raw.update(counterfactual={}, channel="token", intervention="unchanged",
               received=dict(representation="torch.float32", dimension=32, vector_bytes=128, symbol_bytes=8,
                             different=0, used=1152, emitted=1152, certainty_999=1000),
               valid_bridges=1152, different=0, width=32, dtype="torch.float32",
               vector_bytes=128, symbol_bytes=8, entropy_nats=.02)
    raw["cost"].update(method="online", execution_s=.123, elapsed_s=.2)
    return ScoreRow(raw)


def panel():
    data = {}
    for step in READ:
        for edit in EDITS:
            pair = {}
            for channel in PAYLOADS[edit]:
                miss = -1
                if edit == "ordinary":
                    miss = 1 if channel == "latent" else 0
                r = deepcopy(rows(miss))
                r.update(channel=channel, intervention=edit if edit != "ordinary" else "unchanged")
                if channel == "latent" and edit == "ordinary":
                    r["different"] = r["received"]["different"] = 1152
                if edit in ("shift", "donor"):
                    r["counterfactual"] = dict(eligible=1150, original=1150, collision=2)
                pair[channel] = r
            data["balanced", step, edit, 2] = pair
    return data


class PacketPairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = panel()

    def test_equal_totals_can_hide_both_gains_and_losses(self):
        result = matched(self.data, tables=1)
        contrast = result["paired"]["contrasts"]["BA"]
        self.assertEqual([contrast[k] for k in ("left", "right", "gained", "lost", "retained")],
                         [11, 11, 1, 1, 10])
        self.assertEqual(result["paired"]["observed"][0]["different_responses"], 2)
        self.assertNotIn('"events"', json.dumps(result))
        self.assertNotIn('"transport"', json.dumps(result))
        output = render(dict(seed=7612, panels=dict(fresh=result)))
        self.assertIn("fresh | BA | 12 | 11 | 11 | 1 | 1", output)
        self.assertIn("0/1150", output)

    def test_different_inputs_and_unmatched_edits_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Wrong channel or cohort"):
            matched(self.data)
        cases = [("ordinary", "onehot", "decisions", "bad", "path mismatch"),
                 ("ordinary", "token", "assisted", True, "Wrong channel"),
                 ("zero", "latent", "decisions", "bad", "path mismatch"),
                 ("shift", "latent", "intervention", "donor", "Wrong channel"),
                 ("donor", "token", "ids", "wrong", "Unpaired transport")]
        for edit, channel, field, value, expected in cases:
            with self.subTest(edit=edit, field=field):
                data = deepcopy(self.data)
                data["balanced", READ[0], edit, 2][channel][field] = value
                with self.assertRaisesRegex(ValueError, expected):
                    matched(data, tables=1)
        with self.assertRaisesRegex(ValueError, "Missing E4"):
            matched({}, tables=1)

    def test_donor_misses_collision_and_unused_stay_in_coverage(self):
        base = self.data["balanced", READ[1], "ordinary", 2]["token"]
        swap = deepcopy(base)
        swap["intervention"] = "donor"
        swap["counterfactual"] = dict(no_bridge=2, unused=2, missing_donor=10, collision=50,
                                      eligible=1088, responded=1000, original=20)
        scored = audit_change(swap, base)
        self.assertEqual((scored["views"], scored["eligible"], scored["responded"]), (1152, 1088, 1000))
        for key, bad in (("original", 89), ("missing_donor", 11), ("responded", -1), ("invalid", 1)):
            v = deepcopy(swap)
            v["counterfactual"][key] = bad
            with self.assertRaisesRegex(ValueError, "coverage"):
                audit_change(v, base)

    def test_tampered_vector_width_and_fake_sham_are_rejected(self):
        for key, value in (("different", 1), ("used", 1153), ("vector_bytes", 32)):
            data = deepcopy(self.data)
            data["balanced", READ[0], "ordinary", 2]["token"]["received"][key] = value
            with self.assertRaises(ValueError):
                matched(data, tables=1)

    def test_only_registered_development_summaries_are_selected(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            example = dict(parent="A", bank="fresh", experiment="online-shift", arm="balanced")
            for i, change in enumerate(({}, dict(parent="B"), dict(bank="confirm"), dict(arm="binary"),
                                        dict(experiment="online-depth"))):
                folder = root/str(i)
                folder.mkdir()
                (folder/"complete.json").write_text(json.dumps(dict(identity=dict(example, **change))))
            (root/"partial").mkdir()
            self.assertEqual(list(eligible_folders(root, {"checkpoint": "A"}, "fresh")), [root/"0"])
