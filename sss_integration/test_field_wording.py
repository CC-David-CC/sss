"""Check question rewrites, independent command outcomes and a sealed CPU replay."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import torch

from sss.records import file_sha256
from sss.suites.episodic_memory.field_wording import (
    ANCHORS, PANELS, MODE, bank, inspect, markers, value_bank,
)
from sss.suites.episodic_memory.lexicon import IDS
from sss.suites.episodic_memory.second_call import ANSWER, EXECUTE, STOP
from tools.residual.prepare_fields import prepare
from .field_continue import run
from .field_probe import flattened, free, isolated
from .field_wording import comparisons, frozen, measure, transitions, vacant
from .test_field_continue import source_for
from .test_field_probe import oracle


class TestWordOrder(TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.questions = bank(2)

    def test_oracle(self):
        inputs = [p for group in self.questions.values() for p in flattened(group)]
        updated = value_bank(self.questions)
        inputs.extend(p for group in updated.values() for p in flattened(group))
        policy = oracle(inputs)
        with patch(__package__+".field_probe.decode", policy), patch(__package__+".field_wording.decode", policy):
            old = self.questions["read_standard"]
            previous = dict(free=free(None, old, MODE, "cpu"), second=isolated(None, old, MODE, "cpu"),
                            extra={name: free(None, self.questions[key], MODE, "cpu")
                                   for key, name in ANCHORS.items() if name != "fresh"})
            joint = tuple(a[:2]+b[:2] for a, b in zip(old, updated["read_standard"], strict=True))
            previous["extra"]["changed"] = free(None, joint, MODE, "cpu")
            result = measure(None, self.questions, "cpu", previous=previous)
        self.assertEqual(len(result["results"]), 10)
        self.assertEqual(len(result["comparisons"]), 13)
        for key, record in result["results"].items():
            self.assertEqual(record["free"]["exact"]["strict"], 2)
            self.assertEqual(record["free"]["counts"]["queries"], 16)
            self.assertEqual(record["across_values"]["exact"]["both"], 2)
            parts = record["isolated"]
            for label in ("first", "given"):
                self.assertEqual(parts[label]["call"]["strict"], 2)
            self.assertEqual(parts["hidden_field"]["field_token"]["strict"], 0)
            self.assertEqual(parts["hidden_id"]["identifier"]["strict"], 0)
        for changes in (*result["comparisons"].values(), *result["both_values"].values()):
            self.assertEqual(changes["exact"], dict(both=2, gained=0, lost=0, neither=0))

    def test_raw_field_precedes_parse(self):
        for samples in self.questions.values():
            for _, trace in flattened(samples):
                for call in (0, 1):
                    cmd = markers(trace, call, trace.schema)
                    hit = inspect(trace, call, cmd)
                    self.assertTrue(hit["field_token"] and hit["parsed"] and hit["identifier"] and hit["call"])
                    for partial in (cmd[:3], (*cmd[:3], EXECUTE), (*cmd[:3], IDS["<hidden>"], EXECUTE)):
                        r = inspect(trace, call, partial)
                        self.assertTrue(r["field_token"] and r["field_unparsed"])
                        self.assertFalse(r["parsed"] or r["identifier"] or r["call"])
                    self.assertTrue(inspect(trace, call, (ANSWER, STOP))["early"])

    def test_mismatch_and_missing(self):
        self.assertEqual(tuple(self.questions), PANELS)
        self.assertEqual(len(set(comparisons())), 13)
        with self.assertRaises(ValueError):
            measure(None, {"schema": self.questions["schema"]}, "cpu")
        with self.assertRaises(ValueError):
            transitions({"a": [True]*4}, {"a": [True]*8})
        a, b = [True]*4+[False]*4, [True]*3+[False]+[True]*4
        self.assertEqual(transitions({"strict": a}, {"strict": b})["strict"],
                         dict(both=0, lost=1, gained=1, neither=0))

    def test_protect_results_and_endpoints(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "run"
            run_dir.mkdir()
            out = root / "out.json"
            self.assertTrue(vacant(run_dir, out))
            self.assertFalse(vacant(run_dir, run_dir / out.name))
            self.assertFalse(vacant(run_dir, root / "missing" / out.name))
            link = root / "link"
            link.symlink_to(run_dir, target_is_directory=True)
            self.assertFalse(vacant(run_dir, link / out.name))
            part = out.with_suffix(".json.partial")
            for p in (out, part):
                p.symlink_to(root / "nowhere")
                self.assertFalse(vacant(run_dir, out))
                p.unlink()
                p.touch()
                self.assertFalse(vacant(run_dir, out))
                p.unlink()

    def test_sealed_cpu_replay(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder)
            reader, arm = "packet", "together"
            prepare(dest/"data", updates=16)
            parent = source_for(dest, reader)
            root = dest/"target"
            record = run(parent, dest/"data", root, reader, arm, stop=16, mini=True)
            pin, receipt = record["checkpoint"], file_sha256(root/"run.json")
            with self.assertRaisesRegex(ValueError, "Incorrect receipt"):
                frozen(root, reader, arm, pin, "0"*64, mini=True)
            with self.assertRaisesRegex(ValueError, "Unverified endpoint"):
                frozen(root, reader, arm, "0"*64, receipt, mini=True)
            with self.assertRaisesRegex(ValueError, "Changed reader"):
                frozen(root, reader, "apart", pin, receipt, mini=True)
            result = frozen(root, reader, arm, pin, receipt, mini=True)
            self.assertTrue(result["mini"])
            self.assertEqual(result["step"], 18)
            self.assertEqual(result["model"], record["rows"][-1]["model"])
            self.assertEqual(file_sha256(root/"endpoint.pt"), pin)
            self.assertEqual(file_sha256(root/"run.json"), receipt)
            self.assertEqual(result["results"]["read_standard"]["free"],
                             record["rows"][-1]["scores"]["free"])
