"""Small, disposable banks only. No fixture copies from a training run."""

import copy
import json
import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from sss.__main__ import main
from sss.catalog import catalog
from sss.records import digest
from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.chat import CALL, END_TURN, parse_turn, spans, text
from sss.suites.ascii_school.exercises import group, memory, question, rand
from sss.suites.ascii_school.school import School, grade, prepare, stream, verify


class Exercises(unittest.TestCase):
    def test_catalog_cli(self):
        out = StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["suite", "ascii-school"]), 0)
        declared = {s["id"] for s in json.loads(out.getvalue())["skills"]}
        self.assertEqual(declared, {"ascii." + k for k in SKILLS})
        self.assertEqual(
            declared,
            {n["id"] for n in catalog()["nodes"] if n.get("parent") == "ascii"},
        )

    def test_deterministic_unique_complete_and_ascii(self):
        rows = list(stream("offline-fixture", (12, 8, 8)))
        self.assertEqual(rows, list(stream("offline-fixture", (12, 8, 8))))
        self.assertEqual(len({r["id"] for _, r in rows}), len(rows))
        for split in ("practice", "validation", "blind"):
            self.assertEqual({r["skill"] for s, r in rows if s == split}, set(SKILLS))
        for _, row in rows:
            ids, mask = verify(row)
            self.assertLess(max(ids), 128)
            expected = bytes(t for t, m in zip(ids, mask) if m)
            self.assertTrue(grade((ids, mask), expected)["passed"])
            self.assertFalse(grade((ids, mask), expected[:-1] + b"x")["passed"])
            with self.assertRaises(ValueError):
                grade((ids, mask), expected[:-1])

    def test_export_keeps_long_paths_separate(self):
        with TemporaryDirectory() as t:
            path = Path(t) / "diagnostic.jsonl"
            with redirect_stdout(StringIO()):
                main(["ascii-school", "paths", str(path)])
            rows = [json.loads(line) for line in path.read_bytes().splitlines()]
            self.assertEqual(len(rows), 240)
            self.assertEqual(
                Counter(r["hops"] for r in rows), {i: 48 for i in range(4, 9)}
            )
            with self.assertRaises(FileExistsError):
                main(["ascii-school", "paths", str(path)])

    def test_paths_require_map_and_start(self):
        rows = list(group("map", 7, 3))
        self.assertEqual(len(rows), 8)
        for a, b in zip(rows[:4], rows[4:]):
            verify(a)
            verify(b)
            self.assertEqual(
                text(a["items"][0]).splitlines()[0], text(b["items"][0]).splitlines()[0]
            )
            self.assertNotEqual(text(a["items"][-1]), text(b["items"][-1]))
        answers = {text(v["items"][-1]) for v in rows[:4]}
        self.assertEqual(len(answers), 4)
        self.assertTrue({"MISSING", "LOOP"} <= answers)

    def test_lookup_values_swap_and_absent(self):
        for limit in (512, 8192):
            rows = list(memory(limit, 1, "test"))
            self.assertEqual(len(rows), 7)
            for row in rows:
                ids, mask = verify(row)
                self.assertLessEqual(len(ids), limit)
                self.assertEqual(mask.index(1), limit - 32)
            for i in (0, 2, 4):
                a, b = rows[i : i + 2]
                self.assertEqual(a["pair"], b["pair"])
                self.assertNotEqual(text(a["items"][-1]), text(b["items"][-1]))
                self.assertEqual(
                    text(a["items"][0]).splitlines()[-1],
                    text(b["items"][0]).splitlines()[-1],
                )
            self.assertEqual(text(rows[-1]["items"][-1]), "MISSING")

    def test_weather_and_parallel_tools_are_typed_and_inert(self):
        for name, ix, count in (
            ("tool_box", 0, 0),
            ("tool_box", 1, 1),
            ("tool_pair", 1, 2),
            ("weather", 1, 1),
            ("weather", 2, 2),
        ):
            row = question(rand("tools"), name, ix)
            ids, mask = verify(row)
            calls = [turn for _, turn in spans(ids, mask) if turn[0] == CALL]
            self.assertEqual(sum(turn.count(CALL) for turn in calls), count)
            if calls:
                self.assertTrue(all(t[-1] == END_TURN for t in calls))
                with self.assertRaises(ValueError):
                    parse_turn(calls[0][:-1], row["tools"])
                with self.assertRaises(ValueError):
                    parse_turn(calls[0], [])
        row = question(rand("bad"), "tool_pair", 1)
        row["items"][-1]["content"][0]["text"] = "wrong"
        with self.assertRaises(ValueError):
            verify(row)


class GuardIntegration(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.bank = self.root / "bank"
        prepare(self.bank, practice=32, checks=8)
        self.school = School(self.bank, digest("testing"))

    def test_no_overwrite_or_silent_change(self):
        with self.assertRaises(FileExistsError):
            prepare(self.bank)
        blind = self.bank / "blind.jsonl.gz"
        with blind.open("ab") as out:
            out.write(b"changed")
        with self.assertRaisesRegex(ValueError, "digest"):
            School(self.bank, digest("testing"))
        key = next(iter(self.school.lessons))
        lesson = copy.deepcopy(self.school.lessons[key])
        lesson["row"]["skill"] = "other"
        with self.assertRaisesRegex(ValueError, "changed"):
            self.school.example(lesson, key)
        for case in self.school.tree.cases:
            with self.assertRaises(KeyError):
                self.school.read_lesson(case)

    def test_protection_covers_inner_and_final_offsets_with_shared_prefix(self):
        runner = self.school.guard(None, None, round_examples=42)
        prompt = next(
            case["prompt"]
            for case in self.school.tree.cases.values()
            if len(case["prompt"]) > 25
        )
        for offset, suffix in ((0, 0), (7, 0), (4, 4)):
            tokens = [4096] * offset + list(prompt.encode("ascii")) + [5000] * suffix
            runner.make_example = lambda *args: dict(
                tokens=tokens[:-1], targets=tokens[1:]
            )
            with self.assertRaisesRegex(ValueError, "Evaluation prompt"):
                runner._materialize(dict(lesson_ids=[]))
        tokens = [511] + list(prompt.encode("ascii"))[:-1] + [512]
        runner._materialize(dict(lesson_ids=[]))

    def test_guard_detects_lost_question_and_replays_each_skill(self):
        seen = []
        phases = []
        s = self.school

        def native(request, examples, path, parent, fd):
            selected = [x["lesson_id"] for x in examples]
            self.assertEqual(selected, request["lesson_ids"])
            self.assertEqual(len(set(selected)), 42)
            self.assertEqual(
                {s.lessons[k]["skill_id"] for k in selected}, set(s.tree.leaves)
            )
            self.assertTrue(
                all(
                    len(v["tokens"]) == len(v["mask"]) == len(v["targets"])
                    for v in examples
                )
            )
            seen.append(selected)
            return {"candidate_sha256": digest(selected)}

        def evaluate(candidate, split, path, fd):
            phases.append(split)
            return [
                dict(id=key, passed=(i == 0 and not candidate))
                for i, (key, _) in enumerate(s.cases(split))
            ]

        guard = s.guard(native, evaluate, round_examples=42, max_rounds=2)
        request = dict(
            skill_guard=dict(policy_id=guard.policy_id),
            lesson_ids=[],
            batch_size=7,
            steps=12,
        )
        report = guard(request, [], self.root / "run", None, None)["skill_guard"]
        self.assertEqual(phases, ["validation"] * 3)
        self.assertEqual(report["training_steps"], 12)
        self.assertEqual(report["total_examples"], 84)
        self.assertIsNone(report["blind_scores"])
        self.assertFalse(report["qualified"])
        self.assertFalse(report["promoted"])
        for row in report["rounds"]:
            self.assertEqual(len(row["regressed_skills"]), 1)
        self.assertTrue(set(seen[0]).isdisjoint(seen[1]))

    def test_blind_is_checked_only_after_all_validation_gates(self):
        seen = []

        def evaluate(candidate, split, path, fd):
            seen.append(split)
            return [
                dict(id=k, passed=split == "validation" or candidate is None or i > 0)
                for i, (k, _) in enumerate(self.school.cases(split))
            ]

        guard = self.school.guard(
            lambda *a: dict(candidate_sha256="c" * 64), evaluate, round_examples=42
        )
        req = dict(
            skill_guard=dict(policy_id=guard.policy_id),
            lesson_ids=[],
            batch_size=7,
            steps=6,
        )
        report = guard(req, [], self.root / "gated", None, None)["skill_guard"]
        self.assertEqual(seen, ["validation", "validation", "blind", "blind"])
        self.assertEqual(report["state"], "blind_failed")
        self.assertFalse(report["qualified"])

    def test_focus_share_and_replay_duplicate_protection(self):
        guard = self.school.guard(None, None, round_examples=42)
        _, pools = guard._materialize(dict(lesson_ids=[]))
        cursors = Counter()
        for focus in (["ascii.tool_box"], [], list(pools)):
            required = pools["ascii.tool_box"][:3]
            selected = guard._select(pools, focus, cursors, required)
            self.assertEqual(len(set(selected)), 42)
            self.assertTrue(set(required) <= set(selected))
            if len(focus) == 1:
                self.assertEqual(sum(k in pools[focus[0]] for k in selected), 21)

    def test_audit_reconciles_receipts_and_rejects_inconsistent_scores(self):
        from sss.suites.ascii_school.audit import summary

        run = self.root / "audit"

        def native(request, examples, path, parent, fd):
            path.mkdir()
            selection = digest(request["lesson_ids"])
            checkpoint = digest(selection)
            (path / "training.json").write_text(
                json.dumps(
                    dict(
                        selection=selection,
                        candidate_sha256=checkpoint,
                        examples=len(examples),
                        steps=request["steps"],
                        tokens=1000,
                        labels=200,
                        seconds=1,
                        peak_bytes=1,
                    )
                )
            )
            return {"candidate_sha256": checkpoint}

        def evaluate(candidate, split, path, fd):
            path.mkdir()
            records = [
                dict(id=k, passed=False, hits=0, labels=3)
                for k, _ in self.school.cases(split)
            ]
            (path / "results.json").write_text(
                json.dumps(
                    dict(
                        split=split,
                        records=records,
                        candidate_sha256=candidate["candidate_sha256"]
                        if candidate
                        else "0" * 64,
                    )
                )
            )
            return records

        guard = self.school.guard(native, evaluate, round_examples=42)
        req = dict(
            skill_guard=dict(policy_id=guard.policy_id),
            lesson_ids=[],
            batch_size=7,
            steps=6,
        )
        guard(req, [], run, None, None)
        measured = summary(run)
        self.assertEqual(measured["rounds"][0]["exact"], 0)
        self.assertFalse(
            set(self.school.tree.cases) & set(json.dumps(measured).split('"'))
        )
        path = run / "check-0/results.json"
        data = json.loads(path.read_bytes())
        data["records"][0]["hits"] = data["records"][0]["labels"]
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "token evidence"):
            summary(run)
