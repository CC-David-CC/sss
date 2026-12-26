"""Model-neutral lesson selection, scoring and practice isolation."""

from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from sss.adapters.foundation_training import build_pack, validate_pack
from sss.catalog import catalog
from sss.curriculum import exercise_for, foundation_graph
from sss.evaluation import evaluate, freeze, thaw
from sss.foundation_cli import example_archive
from sss.foundations import check, reference
from sss.mastery import GATES
from sss.profiles import ModelProfile
from sss.session_lessons import SKILL, panel, practice_examples, score


class SessionLessons(unittest.TestCase):
    def test_registered_and_separate_from_frozen_ascii(self):
        row, = [n for n in catalog()["nodes"] if n["id"] == SKILL]
        self.assertEqual(row["model_proficiency"], "unmeasured")
        self.assertEqual(row["parent"], "code")
        self.assertEqual(foundation_graph().nodes[SKILL]["status"], "implemented")
        pack = build_pack([SKILL], seed=18, practice_per_gate=4, checks_per_gate=2)
        examples = validate_pack(pack)
        self.assertEqual(len(examples), 24)
        self.assertEqual(len({e.prompt for e in examples}), 24)

    def test_interleaved_failed_stale_and_private_evidence(self):
        # This hand-written case is independent of both generator and reference.
        log = [
            ("K", "p", "U", "x+2"), ("E", "q", "U", "x-5"),
            ("W", "p", "A", "return x+1"), ("P", "q", "A", "return x-5"),
            ("H", "p", "T", "W PASS"), ("J", "p", "private", "note"),
            ("G", "p", "A", "return x+2"), ("C", "p", "T", "W PASS"),
            ("Z", "p", "private", "G PASS"), ("X", "q", "T", "P PASS"),
            ("V", "p", "T", "G PASS"),
        ]
        rows = [dict(id=i, file=f, role=r, text=t) for i, f, r, t in log]
        e = replace(panel()[0], payload=dict(events=rows))
        self.assertTrue(check(e, "E>P,KWH>G"))
        self.assertEqual(reference(e), "E>P,KWH>G")
        for bad in ("-", "E>P", "E>P,K>G", "E>P,KWHJ>G", "E>P,KWHV>G",
                    "K>W,E>P,KWH>G", "E>X,KWH>G", "E>P,E>P,KWH>G", "E>P,EKWH>G"):
            with self.subTest(bad=bad):
                self.assertFalse(check(e, bad))
        altered = replace(e, payload=dict(events=rows[:-1]))
        self.assertTrue(check(altered, "E>P"))
        self.assertFalse(check(altered, "E>P,KWH>G"))

    def test_practice_masks_are_causal_and_never_grant_training(self):
        for gate in GATES:
            for i in range(4):
                e = exercise_for(SKILL, "practice", i, gate=gate)
                plans = reference(e)
                examples = practice_examples(i, gate)
                self.assertEqual(len(examples), 0 if plans == "-" else len(plans.split(",")))
                for row in examples:
                    self.assertEqual(row["source"], e.identity)
                    self.assertFalse(row["training_approved"])
                    self.assertEqual(row["segment_mask"], [False]*(len(row["segments"])-1)+[True])
                    self.assertEqual(row["segments"][-1]["role"], "assistant")
                    self.assertTrue(row["segments"][-1]["rendered"].startswith("return x"))
                    self.assertNotIn("private", str(row["segments"]))
                    self.assertNotIn(row["target_id"]+" PASS", str(row["segments"]))
        self.assertEqual(practice_examples(1, "transfer_recovery"), [])
        retry, = practice_examples(0, "transfer_recovery")
        self.assertIn("framing", [s["kind"] for s in retry["segments"]])
        with tempfile.TemporaryDirectory() as tmp:
            history = example_archive(Path(tmp)/"session", SKILL)
            self.assertEqual(history.records()[-1]["text"],
                             reference(exercise_for(SKILL, "practice", 0, gate="transfer_recovery")))

    def test_common_panel_counts_omissions_and_abstentions(self):
        rows = panel()
        replies = [dict(id=e.identity, answer=reference(e)) for e in rows]
        a = score("text-v1", replies)
        self.assertEqual(a["passed"], 12)
        self.assertFalse(a["mastery_established"])
        b = score("reject-all", [dict(r, answer="-") for r in replies])
        self.assertEqual(b["panel_id"], a["panel_id"])
        self.assertEqual(b["extract"]["passed"], 0)
        self.assertEqual(b["abstain"]["passed"], 4)
        self.assertEqual(score("none", [dict(r, answer=None) for r in replies])["unavailable"], 12)
        for bad in (replies[:-1], replies + replies[:1], [dict(replies[0], id="other")] + replies[1:]):
            with self.assertRaises(ValueError):
                score("bad", bad)

    def test_same_questions_across_profiles_and_missing_inference(self):
        prompts = []
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("bytes", "subwords"):
                path = Path(tmp)/name
                profile = ModelProfile(name, "v1", name, "chat", "local", "v1")
                freeze(path, profile, [SKILL])
                run = thaw(path)
                prompts.append([e.prompt for e in run[2].values()])
                def unavailable(*args):
                    raise TimeoutError
                result = evaluate(run, unavailable, model_inference=False)
                self.assertEqual(result["assessments"][0]["status"], "unavailable")
            self.assertEqual(*prompts)

    def test_choice_requires_relevant_changes_and_order_invariance(self):
        from sss.session_lessons import choices, choice_report
        rows = choices()
        replies = [dict(id=x["id"], answer=x["correct"]) for x in rows]
        fixed = choice_report("fixed", [dict(r, answer="A") for r in replies])
        self.assertEqual((fixed["passed"], fixed["both_verdicts"]), (16, 0))
        replies[1]["answer"] = "B"
        result = choice_report("sensitive", replies)
        self.assertEqual(result["both_verdicts"], 8)
        self.assertEqual(result["both_orders_and_verdicts"], 7)
        with self.assertRaises(ValueError):
            choice_report("bad", replies[:-1])

    def test_cli_hides_evidence_and_checks_direct_replies(self):
        import io
        import json
        from contextlib import redirect_stdout
        from sss.__main__ import main
        for option, size in [([], 12), (["--choice"], 32)]:
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                self.assertEqual(main(["bench", "session-lessons", "prompts", *option]), 0)
            rows = [json.loads(line) for line in stdout.getvalue().splitlines()]
            self.assertEqual(len(rows), size)
            self.assertTrue(all(set(r) == {"prompt", "id"} for r in rows))
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp)/"replies.jsonl"
                path.write_text("".join(json.dumps(dict(id=r["id"], answer=None))+"\n" for r in rows))
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["bench", "session-lessons", "score", *option,
                                           "--model", "offline", str(path)]), 2)
