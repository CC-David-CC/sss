"""Check the released two-field measurements without training data or weights."""

import csv
import json
import unittest
from itertools import product

from tools.residual import field_coverage, field_plot
from tools.residual.field_report import (
    CONDITIONS, DATA, DETAIL, FAMILIES, FULL, LIVE, ORDER, STEPS,
)


def read_table(name):
    with (DATA / f"field-{name}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class FieldReadings(unittest.TestCase):
    def test_registered_order_no_missing_or_duplicated_cells(self):
        arms = [(r["reader"], r["schedule"]) for r in read_table("curve") if r["update"] == "0"]
        self.assertEqual(arms, list(ORDER[:5]))
        for name, times, subtypes in (
            ("curve", STEPS, ("",)), ("live", LIVE, ("",)), ("second", LIVE, CONDITIONS),
            ("transfer", FULL, DETAIL), ("outside", FULL, FAMILIES),
        ):
            with self.subTest(table=name):
                rows = read_table(name)
                cells = [((r["reader"], r["schedule"]), int(r["update"]),
                          r.get("condition", r.get("task", ""))) for r in rows]
                self.assertEqual(cells, list(product(arms, times, subtypes)))
                self.assertTrue(all(None not in r and None not in r.values() for r in rows))
        self.assertEqual(field_plot.render(field_plot.load(DATA)).encode(), (DATA / "field.svg").read_bytes())

    def test_first_two_learning_curves(self):
        for arm, free, prefix, at32, old in (
            (ORDER[0], [0, 0, 30] + [32] * 6, 256, 67, 114),
            (ORDER[1], [0, 25] + [32] * 7, 64, 116, 116),
        ):
            with self.subTest(arm=arm):
                def readings(table):
                    return {int(r["update"]): r for r in read_table(table)
                            if (r["reader"], r["schedule"]) == arm}

                live, curve = readings("live"), readings("curve")
                self.assertEqual([int(r["exact_strict"]) for r in live.values()], free)
                self.assertEqual([int(live[k]["exact_items"]) for k in (0, 32, 12288)], [64, at32, 128])
                self.assertEqual(live[12288]["kept_both"], "32")
                self.assertEqual(min(k for k, r in curve.items() if r["prefix_path"] == "32"), prefix)
                self.assertEqual([int(curve[k]["familiar"]) for k in (0, 8, 128, 12288)], [128, old, 128, 128])
                self.assertEqual(curve[12288]["examples"], "98304")
                if arm == ORDER[0]:
                    self.assertEqual([int(curve[k]["prefix_path"]) for k in (768, 1024)], [29, 32])

    def test_first_two_isolated_calls_and_transfer(self):
        for arm, hidden in ((ORDER[0], [128, 12, 12, 0]), (ORDER[1], [0, 0, 0, 0])):
            with self.subTest(arm=arm):
                def final(table):
                    return [r for r in read_table(table) if (r["reader"], r["schedule"]) == arm
                            and r["update"] == "12288"]

                columns = ("field_items", "id_items", "call_items", "call_strict")
                self.assertEqual({r["condition"]: [int(r[k]) for k in columns] for r in final("second")},
                                 {"given": [128, 128, 128, 32], "hidden_field": [64, 128, 64, 0],
                                  "hidden_id": hidden})
                for r in read_table("transfer"):
                    if (r["reader"], r["schedule"]) == arm and int(r["update"]) in (6144, 12288):
                        self.assertEqual((r["first_items"], r["exact_strict"]),
                                         ("128", "32") if r["condition"] == "changed" else ("0", "0"))
                for r in final("outside"):
                    self.assertEqual(int(r["n"]), FAMILIES[r["task"]])
                    self.assertEqual(int(r["exact"]), 8 if r["task"] == "follow_actor" else 0)

    def check_ordinary_from_parent(self, targeted_arm, ordinary_arm, times, answers, minimum):
        def rows(arm):
            return {int(r["update"]): r for r in read_table("curve")
                    if (r["reader"], r["schedule"]) == arm}

        targeted, ordinary = rows(targeted_arm), rows(ordinary_arm)
        self.assertEqual(tuple(ordinary), STEPS)
        for k in ("prefix_path", "prefix_first", "prefix_calls", "prefix_answer", "familiar"):
            self.assertEqual(ordinary[0][k], targeted[0][k])
        for k, row in ordinary.items():
            self.assertEqual(row["examples"], targeted[k]["examples"])
            self.assertEqual((row["prefix_path"], row["prefix_first"], row["prefix_calls"]), ("0", "32", "0"))
        self.assertEqual([int(ordinary[k]["prefix_answer"]) for k in times], answers)
        self.assertEqual(min(int(r["familiar"]) for r in ordinary.values()), minimum)
        for arm, tokens, labels in ((ordinary, 3212194, 1008629), (targeted, 3505737, 1145024)):
            self.assertEqual([int(arm[12288][k]) for k in ("examples", "tokens", "labels")],
                             [98304, tokens, labels])

    def test_packet_ordinary_matches_budget_and_start(self):
        self.check_ordinary_from_parent(ORDER[0], ORDER[2], (0, 9216, 12288), [32, 4, 19], 127)

    def test_sequence_ordinary_matches_budget_and_start(self):
        self.check_ordinary_from_parent(ORDER[1], ORDER[3], (0, 6144, 9216, 12288), [30, 24, 28, 29], 128)

    def check_ordinary_calls(self, ordinary_arm, hidden_number):
        def rows(name):
            return [r for r in read_table(name) if (r["reader"], r["schedule"]) == ordinary_arm]

        live = rows("live")
        self.assertEqual(tuple(int(r["update"]) for r in live), LIVE)
        for r in live:
            self.assertEqual([int(r[k]) for k in ("first_items", "exact_items", "exact_text",
                                                  "exact_actor", "exact_strict")], [128, 64, 32, 0, 0])
        self.assertEqual(live[-1]["kept_both"], "0")
        second = rows("second")
        self.assertEqual(sum(r["condition"] == "given" for r in second), len(LIVE))
        for r in second:
            if r["condition"] == "given":
                self.assertEqual([int(r[k]) for k in ("default_text", "id_items", "field_items",
                                                      "call_items", "call_strict")], [64, 128, 64, 64, 0])
        self.assertEqual({r["condition"]: [int(r[k]) for k in ("field_items", "id_items", "call_items")]
                          for r in second if r["update"] == "12288"},
                         {"given": [64, 128, 64], "hidden_id": hidden_number, "hidden_field": [64, 128, 64]})
        self.assertTrue(all(r["exact_strict"] == "0" for r in rows("transfer")))
        self.assertTrue(all(r["exact"] == "0" for r in rows("outside")))
        self.assertEqual({r["condition"]: (int(r["count_correct"]), int(r["count_first"]))
                          for r in rows("transfer") if r["update"] == "12288"},
                         {"changed": (64, 128), "wording": (4, 0), "schema": (0, 0)})

    def test_packet_ordinary_second_request(self):
        self.check_ordinary_calls(ORDER[2], [64, 8, 4])

    def test_sequence_ordinary_second_request(self):
        self.check_ordinary_calls(ORDER[3], [0, 0, 0])

    def table_by_arm(self, table, reader, schedule):
        return {(int(row["update"]), row.get("condition", row.get("task", ""))): row
                for row in read_table(table)
                if (row["reader"], row["schedule"]) == (reader, schedule)}

    def test_all_schedules_share_each_reader_start(self):
        # Free predictions, partial calls and controls are deterministic at update zero.
        def at_start(table, reader, schedule):
            rows = self.table_by_arm(table, reader, schedule)
            ignore = {"schedule", "probe_s", "train_s"}
            return {condition: {k: v for k, v in row.items() if k not in ignore}
                    for (step, condition), row in rows.items() if step == 0}

        for reader in ("packet", "sequence"):
            for table in ("curve", "live", "second", "transfer", "outside"):
                base = at_start(table, reader, "ordinary")
                self.assertTrue(base)
                for arm in ("apart", "together"):
                    if (reader, arm) not in ORDER[:5]:
                        continue
                    with self.subTest(reader=reader, table=table, arm=arm):
                        self.assertEqual(at_start(table, reader, arm), base)

    def test_question_spacing_has_equal_training_budgets(self):
        def budgets(reader, schedule):
            rows = self.table_by_arm("curve", reader, schedule)
            self.assertEqual(set(rows), {(t, "") for t in STEPS})
            return [(step, int(rows[step, ""]["examples"]), int(rows[step, ""]["tokens"]),
                     int(rows[step, ""]["labels"])) for step in STEPS]

        # Every recorded checkpoint follows a complete eight-update block.
        self.assertTrue(all(step % 8 == 0 for step in STEPS))
        reference = budgets("packet", "together")
        for reader in ("packet", "sequence"):
            for schedule in ("apart", "together"):
                if (reader, schedule) in ORDER[:5]:
                    self.assertEqual(budgets(reader, schedule), reference)
        self.assertEqual(reference[-1], (12288, 98304, 3505737, 1145024))

    def test_first_call_and_answer_do_not_substitute_for_complete_paths(self):
        for name in ("live", "transfer"):
            for r in read_table(name):
                n = int(r["count_n"])
                self.assertEqual(n, 128)
                for column in ("first", "calls", "correct", "exact"):
                    groups = int(r[column + "_strict"])
                    individuals = int(r[column + "_items"])
                    self.assertEqual(individuals, int(r["count_" + column]))
                    self.assertLessEqual(4 * groups, individuals)
                    self.assertLessEqual(individuals, 96 + groups)
                    for a, b in (("text", "actor"), ("original", "swapped")):
                        x, y = (int(r[column + "_" + k]) for k in (a, b))
                        self.assertTrue(max(0, x + y - 32) <= groups <= min(x, y))
                for suffix in ("strict", "items"):
                    scores = {k: int(r[k + "_" + suffix]) for k in ("first", "calls", "correct", "exact")}
                    self.assertLessEqual(scores["calls"], scores["first"])
                    self.assertLessEqual(scores["exact"], min(scores["calls"], scores["correct"]))

    def test_spacing_first_full_score_and_later_regression(self):
        def scores(table, schedule, column):
            rows = self.table_by_arm(table, "packet", schedule)
            return [int(row[column]) for row in rows.values()]

        together = scores("live", "together", "exact_strict")
        apart = scores("live", "apart", "exact_strict")
        self.assertEqual([a - b for a, b in zip(together, apart, strict=True)], [0, 0, -2, 1] + [0] * 5)
        self.assertEqual(apart, [0, 0, 32, 31] + [32] * 5)
        paths = scores("curve", "apart", "prefix_path")
        self.assertEqual(paths, [0] * 5 + [32, 29, 32, 31] + [32] * 10)
        for schedule, at32, at128, at512 in (("together", 67, 126, 128), ("apart", 70, 128, 127)):
            live = self.table_by_arm("live", "packet", schedule)
            self.assertEqual([int(live[k, ""]["exact_items"]) for k in (32, 128, 512)], [at32, at128, at512])
            self.assertEqual(live[12288, ""]["kept_both"], "32")
            probe = live[512, ""]
            self.assertEqual([int(probe[k]) for k in ("count_first", "count_calls", "count_correct")],
                             [128, 128, at512])
            familiar = scores("curve", schedule, "familiar")
            self.assertEqual([familiar[STEPS.index(k)] for k in (8, 128, 12288)], [114, 128, 128])

    def test_packet_apart_controls_and_transfer(self):
        second = self.table_by_arm("second", "packet", "apart")
        metrics = ("field_items", "id_items", "call_items", "call_strict")
        actual = {c: [int(second[12288, c][k]) for k in metrics] for c in CONDITIONS}
        self.assertEqual(actual, {"given": [128, 128, 128, 32], "hidden_field": [64, 128, 64, 0],
                                  "hidden_id": [60, 2, 2, 0]})
        change = self.table_by_arm("transfer", "packet", "apart")
        for t in (6144, 12288):
            self.assertEqual([int(change[t, c]["exact_strict"]) for c in DETAIL], [32, 0, 0])
        self.assertEqual([int(change[12288, c]["first_items"]) for c in DETAIL], [128, 0, 0])
        self.assertEqual([int(change[12288, c]["correct_items"]) for c in DETAIL], [128, 16, 12])
        outside = self.table_by_arm("outside", "packet", "apart")
        for task, n in FAMILIES.items():
            self.assertEqual(int(outside[12288, task]["n"]), n)
            self.assertEqual(int(outside[12288, task]["exact"]), 8 if task == "follow_actor" else 0)

    def test_published_scores_and_missing_cells(self):
        rows = [line.split("|")[1:-1] for line in (DATA / "FIELD-RESULTS.md").read_text().splitlines()
                if line.startswith("|")]
        rows = [[cell.strip() for cell in cells] for cells in rows]
        columns = ("field_items", "id_items", "call_items", "call_strict")
        for reader, arm in ORDER:
            label = [reader.title(), arm.title()]
            live = self.table_by_arm("live", reader, arm)
            if not live:
                self.assertIn(label + ["—"] * 8, rows)
                continue
            cells = [live[k, ""]["exact_strict"] for k in (0, 32, 128, 512, 6144, 9216, 12288)]
            self.assertIn(label + cells + [live[12288, ""]["kept_both"]], rows)
            second = self.table_by_arm("second", reader, arm)
            for key, title in (("given", "None"), ("hidden_field", "Field word"), ("hidden_id", "Returned number")):
                actual = [second[12288, key][k] for k in columns]
                self.assertIn([reader.title() + " " + arm, title] + actual, rows)

    def test_practice_exposure(self):
        evidence = json.loads((DATA / "field-coverage.json").read_bytes())
        self.assertEqual(evidence["parent_sha256"], list(field_coverage.PINS))
        self.assertEqual((evidence["tokens"], evidence["labels"]), (32674617, 10259230))
        for stage in ("base", "ordinary", "apart", "together"):
            panels = evidence[stage]
            self.assertEqual(panels["fresh"]["questions"]["exact"], 64 if stage in ("base", "ordinary") else 128)
            self.assertEqual(panels["wording"]["first"]["exact"], 128)
            self.assertEqual(panels["schema"]["questions"]["exact"], 0)
            for panel, part, missing in (("wording", "questions", "follow"), ("schema", "first", "origin")):
                self.assertEqual(panels[panel][part], dict(exact=0, items=128, uncovered=128, unseen_tokens=[missing]))
