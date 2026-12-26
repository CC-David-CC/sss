import copy
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from sss.records import digest, file_sha256
from sss_integration import test_lookup_fork as fork_fixture
from sss_integration.lookup_resume import check_records, protected_at, verify_resume


class LookupResumeRecordsTests(unittest.TestCase):
    def setUp(self):
        self.schedule = [
            {"round": 3, "control": ["a", "b"], "treatment": ["a", "c"], "cursors_after": {"x": 2}},
            {"round": 4, "control": ["d", "e"], "treatment": ["d", "f"], "cursors_after": {"x": 4}},
        ]
        self.panels = {"fresh": {3: [("p", None, "s")], 4: [("q", None, "s")]}}
        self.rows = [
            {"tokens": 10, "seconds": 1.0}, {"tokens": 20, "seconds": 2.0},
            {"tokens": 30, "seconds": 3.0, "selection": digest(["a", "b"]),
             "fresh_panel": digest(["p"]), "train_loss": 0.2, "validation_loss": 0.3, "fresh_loss": 0.4},
            {"tokens": 40, "seconds": 4.0, "selection": digest(["d", "e"]),
             "fresh_panel": digest(["q"]), "train_loss": 0.2, "validation_loss": 0.3, "fresh_loss": 0.4},
        ]
        self.meta = {"round": 4, "cursors": {"x": 4}}

    def test_accepts_matched_committed_history(self):
        check_records(self.rows, 2, self.schedule, "control", self.panels, self.meta)
        treatment = copy.deepcopy(self.rows)
        treatment[2]["selection"] = digest(["a", "c"])
        treatment[3]["selection"] = digest(["d", "f"])
        check_records(treatment, 2, self.schedule, "treatment", self.panels, self.meta)

    def test_rejects_unplanned_selection_panel_cursor_or_budget(self):
        for field, value, message in (
            ("selection", "bad", "Selection differs"),
            ("fresh_panel", "bad", "Fresh panel differs"),
            ("train_loss", float("nan"), "Invalid recorded"),
            ("tokens", 20, "Invalid recorded"),
        ):
            altered = copy.deepcopy(self.rows)
            altered[2][field] = value
            with self.assertRaisesRegex(ValueError, message):
                check_records(altered, 2, self.schedule, "control", self.panels, self.meta)
        with self.assertRaisesRegex(ValueError, "Saved cursor"):
            check_records(self.rows, 2, self.schedule, "control", self.panels,
                          {"round": 4, "cursors": {"x": 3}})
        with self.assertRaisesRegex(ValueError, "committed round"):
            check_records(self.rows, 2, self.schedule, "control", self.panels,
                          {"round": 5, "cursors": {"x": 4}})

    def test_protected_items_only_expand_after_no_regression(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "baseline.json").write_text(json.dumps({"passed": ["a"]}))
            for n, hits in enumerate((["a", "b"], ["a"], ["a", "b", "c"], ["a", "b"]), 1):
                folder = root / f"r{n:06d}"
                folder.mkdir()
                (folder / "assessment.json").write_text(json.dumps({"passed": hits}))
            self.assertEqual(protected_at(root, 2), {"a", "b"})
            self.assertEqual(protected_at(root, 4), {"a", "b", "c"})


class LookupResumeBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fork_fixture.LookupForkTests("test_fork_keeps_independent_identical_weights_and_optimizer")
        self.fixture.setUp()
        self.fixture.create()
        self.fork_pin = file_sha256(self.fixture.dest / "fork.json")
        self.rows = [{} for _ in range(512)]
        self.rows[-1] = {"candidate": self.fixture.candidate}
        self.plans = [{"parent": self.fixture.candidate, "identity": "2" * 64,
                       "schedule": [{"round": 513}, {"round": 514}]}]
        self.guard = SimpleNamespace(policy_id="1" * 64)
        self.net = MagicMock()
        self.net.parameters.return_value = [object()]
        self.patches = [
            patch("sss_integration.lookup_resume.verify_contract"),
            patch("sss_integration.lookup_resume.read_run", return_value=(self.fixture.meta["initial"], self.rows)),
            patch("sss_integration.lookup_resume.protected_at", return_value={"fixture"}),
            patch("sss_integration.lookup_resume.new_model", return_value=self.net),
            patch("sss_integration.lookup_resume.identity", return_value=self.fixture.candidate),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in reversed(self.patches):
            p.stop()
        self.fixture.tearDown()

    def verify(self):
        f = self.fixture
        return verify_resume(f.source, f.dest, f.contract, f.pin, self.fork_pin, 4201,
                             "control", "a" * 40, self.guard, {}, self.plans, {}, [])

    def test_initial_fork_boundary_is_verified(self):
        result = self.verify()
        self.assertEqual((result["seed"], result["end"], result["candidate"]),
                         (4201, 512, self.fixture.candidate))
        self.assertEqual((result["continuation_tokens"], result["continuation_training_seconds"]), (0, 0))

    def test_uncommitted_next_round_is_not_silently_accepted(self):
        (self.fixture.dest / "r000513").mkdir()
        with self.assertRaisesRegex(ValueError, "Uncommitted round"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
