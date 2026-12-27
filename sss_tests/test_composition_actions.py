"""Post-hoc observations must respect the issued calls and folded table views."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import solve_path
from sss.suites.ascii_school.learned.grading import grade
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from sss_tests.test_composition_instructions import fixture
from tools.residual.learned.action_pairs import action_pair, build, describe


def saved(episodes, desc, events):
    mode = "binary" if len(episodes[0]) == 1 else "balanced"
    scores, flags, _ = grade(episodes, desc, events, mode)
    return dict(groups=[[*gid, flags[gid]] for gid in flags], scores=scores, events=events,
                ids=digest(list(flags)), decisions=digest(events), assisted=False, shifted=False,
                cost=dict(method="offline_join", calls=scores["all"]["calls"]))


class Actions(unittest.TestCase):
    def test_identical_letters_can_be_a_wrong_route(self):
        episodes, desc, events = fixture()
        for i, (gid, views) in enumerate(desc):
            if gid[2] != "BA":
                continue
            for j in (0, 1, 3):
                first, last = events[6*i+j]
                middle, value = solve_path(episodes[0], views[j][1], (0, 0))
                first[2], first[6] = 0, middle
                last[5], last[6] = middle, value+PAYLOAD
        raw = saved(episodes, desc, events)
        result = json.loads(json.dumps(describe(episodes, raw)))
        self.assertEqual(result["same_issued_pair"]["BA"], {"AA": 12})
        for row in result["views"]["BA"].values():
            self.assertEqual(row["executed"], {"AA": 12})
            self.assertEqual(row["correct_path"]["AA"], 0)
            self.assertEqual(row["second_source"], {"returned": 12})
            self.assertEqual(row["second_received_gold_key"]["AA"], 0)
            self.assertEqual(row["correct_first_given_choice"]["AA"], 12)
            self.assertEqual(row["correct_final_given_input"]["AA"], 12)
            self.assertEqual(row["first_error"], {"1_operation": 12})

    def test_every_table_relation_covers_two_genuine_reads(self):
        episodes, desc, events = fixture(False)
        observed = describe(episodes, saved(episodes, desc, events))
        self.assertEqual(len(observed["views"]), 16)
        for pair, readings in observed["views"].items():
            self.assertEqual(observed["same_issued_pair"][pair], {pair: 12})
            for row in readings.values():
                self.assertEqual(row["executed"], {pair: 12})
                for field in ("correct_first_given_choice", "correct_final_given_input",
                              "second_received_emission", "second_received_gold_key", "correct_path"):
                    self.assertEqual(row[field], {pair: 12})
        for seq in ("CA", "AC", "DD"):
            ix = 6*next(i for i, (g, _) in enumerate(desc) if g[2] == seq)
            with self.assertRaises(ValueError):
                action_pair(events[ix], events[ix][0][5], tables=1)

    def test_mistaken_table_is_distinct_from_wrong_reader_output(self):
        episodes, desc, events = fixture(False)
        idx = 6*next(i for i, (g, _) in enumerate(desc) if g[2] == "BA")
        first, second = events[idx]
        key, answer = solve_path(episodes[0], first[5], (3, 2))
        first[1], first[6] = 1, key
        second[1], second[5], second[6] = 1, key, answer+PAYLOAD
        out = describe(episodes, saved(episodes, desc, events))["views"]["BA"]["original"]
        self.assertEqual(out["executed"], {"BA": 11, "DC": 1})
        self.assertEqual(out["correct_first_given_choice"]["DC"], 1)
        self.assertEqual(out["correct_final_given_input"]["DC"], 1)
        self.assertEqual(out["correct_path"]["DC"], 0)

    def test_second_source_and_changed_views(self):
        episodes, desc, events = fixture()
        index = 6*next(i for i, (g, _) in enumerate(desc) if g[2] == "BA")
        first, second = events[index]
        second[3], second[5] = 0, first[5]
        events[index+3][1][2] = 1
        row = describe(episodes, saved(episodes, desc, events))
        self.assertEqual(row["same_issued_pair"]["BA"], {"BA": 11, "varied": 1})
        self.assertEqual(row["views"]["BA"]["original"]["second_source"]["initial"], 1)
        self.assertEqual(row["views"]["BA"]["original"]["first_error"]["2_source"], 1)
        self.assertEqual(row["views"]["BA"]["order"]["executed"]["BB"], 1)

    def test_failed_stops_invalid_actions_and_early_return(self):
        a = [1, 0, 1, 0, 0, 2, 6, STOP, 1, 1]
        b = [1, 0, 0, 1, 1, 6, PAYLOAD, 0, 1, 0]
        self.assertEqual(action_pair([a, b], 2), ("BA", "BA"))
        self.assertEqual(action_pair([a, [1, 1, 1, 1, 1, 6, -1, -1, 0, 0]], 2), ("BD", "incomplete"))
        self.assertEqual(action_pair([[1, 0, 0, 0, 1, 2, PAYLOAD, STOP, 1, 1]], 2),
                         ("incomplete", "incomplete"))
        for bad in ([a], [a, b, b], [a, b[:-1]+[1]], [a, b[:5]+[2]+b[6:]]):
            with self.assertRaises(ValueError):
                action_pair(bad, 2)

    def test_match_two_checkpoints_against_reduced_hashes(self):
        episodes, desc, events = fixture()
        data = saved(episodes, desc, events)
        refs = {k: data[k] for k in ("ids", "decisions")}
        panels = ("validation", "fresh")
        record = dict(arm="binary", experiment="E2", parent="p", bank="b", order="o", seed=7612)
        run = dict(seed=7612, parent="p", bank="b", matched_order="o", models={}, fingerprints={},
                   panels={p: dict(counts={}) for p in panels})
        summary = {"runs": {"7612-binary": run}}
        with TemporaryDirectory() as work, patch("tools.residual.learned.action_pairs.validated_bank",
                                                 return_value=episodes):
            d = Path(work)/digest(record)
            d.mkdir()
            for step in (9216, 12288):
                tag = str(step)
                (d/tag).mkdir()
                raw = json.dumps(dict(panels=dict.fromkeys(panels, data), step=step, model=tag)).encode()
                (d/tag/"observations.json").write_bytes(raw)
                receipt = dict(model=tag, sha256="p", observations=sha256(raw).hexdigest(), status="COMPLETE",
                               code="c", identity=record, folder=tag, step=step, run_id=d.name)
                (d/f"step-{tag}.json").write_text(json.dumps(receipt))
                run["models"][tag] = dict(model=tag, pin="p", code="c")
                run["fingerprints"][tag] = dict.fromkeys(panels, refs)
                for p in panels:
                    run["panels"][p]["counts"][tag] = data["scores"]
            result = build(summary, [d])
            self.assertEqual(len(result["runs"]["7612-binary"]), 4)
            with self.assertRaises(ValueError):
                build(summary, [d, d])
            changed = deepcopy(summary)
            changed["runs"]["7612-binary"]["fingerprints"]["9216"]["fresh"]["decisions"] = "changed"
            with self.assertRaises(ValueError):
                build(changed, [d])
