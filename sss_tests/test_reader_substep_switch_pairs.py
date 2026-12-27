from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
import json

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_field_switch import readings
from sss_tests.test_reader_substep_switch_clock import fixture as clock_fixture
from tools.residual.reader_substeps import aggregates
from tools.residual.reader_substeps_switch_pairs import (
    FORKS, PANELS, PINS, SEEDS, WIDTH, endpoints, masks, reconcile, report, summarize, sustained_rates,
)


def zeros(width):
    return [[0]*(48*width) for _ in range(4)]


def example():
    runs = {fork: {seed: [] for seed in SEEDS} for fork in FORKS}
    for fork, arms in runs.items():
        for seed, history in arms.items():
            for end in sorted(set(readings(fork, "total")+readings(fork, "composition"))):
                cfg = dict(seed=seed, fork=fork, field_parent=PINS[fork][seed], schedule="p4_compose")
                cells = {n: dict(membership=dict(strict=0), stages=[dict(exact=0)]) for n in WIDTH}
                panel = dict(native=dict(cells=cells), fields={"26": dict(membership=dict(strict=576))})
                scores = {p: deepcopy(panel) for p in ("practice", *PANELS)}
                history.append(dict(sha256=digest([fork, seed, end]), design=cfg,
                                    rows=[dict(step=end, scores=scores)]))
    counts = {p: {n: summarize(zeros(w), w) for n, w in WIDTH.items()} for p in PANELS}
    seeds = {str(s): dict(pins=[b["sha256"] for b in endpoints(runs, s, "composition")],
                          counts=deepcopy(counts)) for s in SEEDS}
    return runs, dict(match="composition", seeds=seeds)


class SwitchPairs(unittest.TestCase):
    def test_rates_use_both_milestones_and_only_the_selected_waves(self):
        for match, count, early in (("composition", 16, 832), ("total", 24, 1664)):
            groups, clock = clock_fixture(count)
            runs, record = example()
            record["match"] = match
            by_step = {(fork, seed, point["rows"][0]["step"]): point
                       for fork in FORKS for seed in SEEDS for point in runs[fork][seed]}
            for group in groups:
                for run in group:
                    design = run["design"]
                    key = design["fork"], design["seed"], run["rows"][0]["step"]
                    if key in by_step:
                        point = by_step[key]
                        design.update(point["design"])
                        point["sha256"] = run["sha256"]
                        scores = point["rows"][0]["scores"]
                        for cell in scores["fresh"]["native"]["cells"].values():
                            cell["change"] = dict(retained=0, gained=0, lost=0)
                        run["rows"] = point["rows"]
            for seed in SEEDS:
                points = endpoints(runs, seed, match)
                record["seeds"][str(seed)]["pins"] = [r["sha256"] for r in points]
                rows = zeros(12)
                for row, point, n in zip(rows, points, (5, 2, 1, 3)):
                    row[:n] = [1]*n
                    point["rows"][0]["scores"]["fresh"]["native"]["cells"]["omitted"]["membership"]["strict"] = n
                record["seeds"][str(seed)]["counts"]["fresh"]["omitted"] = summarize(rows, 12)
            rates = sustained_rates(groups, clock, record, match)
            self.assertIn(f"|24576|omitted|2|2|2|6|9159|{early}|{9159+early}|"
                          f"{6/early:.6f}|{6/(9159+early):.6f}|", rates)
            self.assertIn("|49152|omitted|1|1|1|3|22386|832|23218|", rates)
            with self.assertRaisesRegex(ValueError, "comparison endpoints"):
                sustained_rates(groups[:-1], clock[:-1], record, match)
            record["seeds"]["7613"]["pins"].reverse()
            with self.assertRaisesRegex(ValueError, "Changed endpoints"):
                sustained_rates(groups, clock, record, match)

    def test_groups_and_tables_have_different_denominators(self):
        rows = zeros(12)
        # Four shared, three late-only, two early-only. Two tables improve,
        # one worsens and one exchanges hits without changing its total.
        for row in rows:
            row[:4] = [1]*4
        for row in rows[:2]:
            row[27] = row[36] = 1
        for row in rows[2:]:
            row[4] = row[12] = row[37] = 1
        rows[0][50] = rows[3][51] = 1
        total = [sum(r) for r in rows]
        summary = summarize(rows, 12)
        self.assertEqual(reconcile(summary, total, 12), (4, 2, 3, 567, 1, 2, 45, 1))
        for idx in range(4):
            bad = total[:]
            bad[idx] += 1
            with self.assertRaises(ValueError):
                reconcile(summary, bad, 12)
        summary["differences"][12] -= 1
        summary["differences"][13] += 1
        with self.assertRaises(ValueError):
            reconcile(summary, total, 12)

    def test_bounds_and_table_order(self):
        for width in (12, 36):
            rows = zeros(width)
            for r in rows[:2]:
                r[:width] = [1]*width
            for trial, sign in ((rows, -1), (rows[::-1], 1)):
                result = summarize(trial, width)
                self.assertEqual(result["differences"][width+sign*width], 1)
                self.assertEqual(reconcile(result, [sum(r) for r in trial], width)[4], sign*width)
            for bad in (rows[:3], [r[:-1] for r in rows], [rows[0], rows[1], rows[2], [True]*len(rows[3])]):
                with self.assertRaises(ValueError):
                    summarize(bad, width)

    def test_clocks_and_panels_cannot_be_substituted(self):
        runs, record = example()
        rows = report(runs, record, "composition")
        self.assertEqual(rows["ranges"].count("unresolved"), 4)
        self.assertEqual(rows["paired"].count("|0|0|0|0|0|"), 12)
        self.assertEqual(rows["flags"].count("|True|False|False|False|False|"), 6)
        with self.assertRaises(ValueError):
            report(runs, dict(record, match="total"), "total")
        for seed in SEEDS:
            record["seeds"][str(seed)]["pins"] = [b["sha256"] for b in endpoints(runs, seed, "total")]
        record["match"] = "total"
        report(runs, record, "total")
        record["seeds"]["7614"]["counts"].pop("fresh")
        with self.assertRaises(ValueError):
            report(runs, record, "total")

    def test_mask_extraction_replays_aggregate_and_step(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            for name in ("ready", "archive.ok"):
                (path/name).write_text("abc 42\n")
            panel = {p: dict(native=dict(cells={n: dict(groups=[0, 1]) for n in WIDTH})) for p in PANELS}
            row = dict(step=27648, scores=panel)
            run = dict(rows=[row], boundary=deepcopy(panel))
            (path/"run.json").write_text(json.dumps(run))
            (path/"step-27648.json").write_text(json.dumps(row))
            previous = {}
            aggregates(run["boundary"], previous)
            aggregates(row["scores"], previous)
            public = dict(sha256="abc", archive=dict(aggregate=digest(run), size=42))
            public["archive"]["run_sha256"] = sha256((path/"run.json").read_bytes()).hexdigest()
            self.assertEqual(masks(path, public)["fresh"]["familiar"], [0, 1])
            bad = deepcopy(public)
            bad["archive"]["aggregate"] = "changed"
            with self.assertRaises(ValueError):
                masks(path, bad)
            (path/"step-27648.json").write_text("{}")
            with self.assertRaises(ValueError):
                masks(path, public)
            # Swapping both private masks preserves totals, overlap and step agreement.
            altered = json.loads((path/"run.json").read_bytes())
            for scores in (altered["boundary"], altered["rows"][0]["scores"]):
                scores["fresh"]["native"]["cells"]["familiar"]["groups"].reverse()
            (path/"run.json").write_text(json.dumps(altered))
            (path/"step-27648.json").write_text(json.dumps(altered["rows"][0]))
            with self.assertRaisesRegex(ValueError, "source recording"):
                masks(path, public)
