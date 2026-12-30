"""Independent invariants and retained score checks."""

import json
import math
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from random import Random

from sss.suites.ascii_school.coherence_lattice import (
    KEYS,
    SEED,
    STEADY,
    N,
    Pulse,
    bessel_ratio,
    correction,
    drift,
    equilibrium,
    evolve,
    feedback_trial,
    frozen_copy,
    new_bank,
    read,
    recipient,
    remap,
    responses,
    reversal,
    trajectory,
    write,
)
from tools.residual.coherence_figures import measurements, timeline
from tools.residual.coherence_lattice import REPORT as BASE
from tools.residual.coherence_lattice import (
    fingerprints,
    ordered_counts,
    panel,
    switch_controls,
    verify,
)
from tools.residual.search_30m import search


class LocalRule(unittest.TestCase):
    def test_bessel_by_integration(self):
        # Integrate the density on a circle, independent of the power series.
        z = [math.cos(j * math.tau / 512) for j in range(512)]
        for k in [0, 1e-4, 0.25, 1, 3.27, 4, 15]:
            w = [math.exp(k * x) for x in z]
            self.assertAlmostEqual(
                bessel_ratio(k), math.fsum(x * y for x, y in zip(z, w)) / math.fsum(w), places=13
            )

    def test_rest(self):
        for r in [1, 4, 6, 8, 12]:
            self.assertEqual(evolve(0, 1, 24, r=r), 0)
            self.assertLess(drift(0.2, 0, r), 0)
            self.assertLess(drift(0.2, -1, r), drift(0.2, 0, r))
        self.assertAlmostEqual(evolve(1, 0, 4), math.exp(-1), places=14)

    def test_growth(self):
        for r in [4.0, 6.0, 8.0]:
            self.assertLess(drift(0.1, 4 / r, r), 0)
            self.assertEqual(equilibrium(4 / r, r), 0)
        self.assertLess(drift(0.001, 0.49), 0)
        self.assertGreater(drift(0.001, 0.51), 0)
        self.assertAlmostEqual(drift(STEADY, 1), 0, places=13)
        self.assertAlmostEqual(STEADY, 3.325848099017028, places=12)

    def test_pulse_interpolation(self):
        p = Pulse()
        errors = [
            abs(p.step(k, c) - evolve(k, c, 1, max_dt=1 / 128))
            for k in [1e-6, 0.01, 0.02, 0.1, 0.921, 1.87, 2.4, 2.9, 3.31, 4.0]
            for c in [0, 0.5, 1]
        ]
        self.assertLess(max(errors), 1e-6)

    def test_reversal_step_halving(self):
        for age in (4, 8, 16, 32, 64):
            a = reversal(age, "clr")
            b = reversal(age, "clr", 1 / 128)
            self.assertAlmostEqual(a["cross"], b["cross"], places=6)
            self.assertAlmostEqual(a["half"], b["half"], places=6)
            self.assertLess(a["cross"], a["half"])

    def test_ema_exact(self):
        for age in (4, 8, 16, 32, 64):
            expected = 4 * math.log(2 - math.exp(-age / 4))
            self.assertAlmostEqual(reversal(age, "ema")["cross"], expected, places=8)

    def test_absorbing(self):
        self.assertIsNone(reversal(32, "clr", prune=True)["cross"])
        self.assertGreater(reversal(32, "ema", prune=True)["cross"], 0)

    def test_feedback_step_halving(self):
        for pull in (False, True):
            a = feedback_trial(1, pull)
            b = feedback_trial(1, pull, dt=1 / 128)
            self.assertAlmostEqual(a["old"], b["old"], places=7)
            self.assertAlmostEqual(a["new"], b["new"], places=7)
            self.assertLessEqual(abs(a["takeover"] - b["takeover"]), 1 / 64)
        self.assertIsNone(feedback_trial(0.5, True)["takeover"])
        self.assertLess(feedback_trial(0.5, False)["takeover"], 43)


class GraphTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((BASE / "results.json").read_text())
        cls.tables = {s: panel(s) for s in ["validation", "fresh"]}

    def test_design(self):
        for s, agree in [("validation", 51), ("fresh", 68)]:
            rows = self.tables[s]
            self.assertEqual(len(rows), 48)
            self.assertEqual(sum(b[a[k]] == a[b[k]] for a, b in rows for k in KEYS), agree)
        self.assertFalse(set(self.tables["fresh"]) & set(self.tables["validation"]))

    def test_invalid_panel(self):
        with self.assertRaises(ValueError):
            panel("confirm")

    def test_blind(self):
        self.assertIsNone(read([0.0] * N))
        self.assertIsNone(read([SEED] * N))
        self.assertEqual(read([SEED, 2.5, 0]), 1)

    def test_reset_and_paths(self):
        for d in self.report["panels"].values():
            self.assertEqual(d["CL02"]["retained"], 1152)
            self.assertEqual(d["CL02"]["blank"], 0)
            self.assertEqual(d["CL02"]["rotate"], 0)
            self.assertEqual(d["CL04"]["paths"], 4608)
            self.assertEqual(d["CL04"]["ordered_exact"], 4608)
            self.assertEqual(d["CL04"]["ema_exact"], 4608)
            self.assertEqual(d["CL04"]["shift_final"], 0)
            self.assertEqual(d["CL04"]["reverse_nonpalindromic"], 0)
            self.assertEqual(d["CL04"]["order_blind_oracle_exact"], 2304)

    def test_key_flow(self):
        for a, b in self.tables["fresh"]:
            for x in KEYS:
                self.assertEqual(trajectory((a, b), x, (1, 0, 1)), (b[x], a[b[x]], b[a[b[x]]]))
                self.assertNotEqual(trajectory((a, b), x, (1, 0, 1), 1)[-1], b[a[b[x]]])

    def test_alignment(self):
        a, b = self.tables["fresh"][0]
        k = [new_bank(), new_bank()]
        for op, f in enumerate([a, b]):
            for x in KEYS:
                k[op][x][f[x]] = 3.0
        p = [(7 * x + 1) % N for x in KEYS]
        self.assertEqual(recipient(remap(k, p), p), responses(k))
        self.assertNotEqual(recipient(k, p), responses(k))

    def test_control_reproduced(self):
        durations = json.loads((BASE / "durations.json").read_text())
        rows = self.report["panels"]["fresh"]["CL01"]
        for model in ("ema", "clr"):
            expected = [r["correct"] for r in rows if r["sigma"] == 0.1 and r["model"] == model]
            self.assertEqual(expected, durations["fresh"]["common_one"][model])

    def test_report_pins_and_control_direction(self):
        for split, pin in fingerprints().items():
            result = self.report["panels"][split]
            self.assertEqual(result["fixture_sha256"], pin)
            self.assertEqual(result["CL05"]["clr"], result["one_hop"])
            self.assertLess(result["CL05"]["shared"], result["one_hop"])
            self.assertLess(result["CL05"]["mixed"], result["one_hop"])
            self.assertEqual(result["CL06"]["aligned"], result["one_hop"])
            self.assertLess(result["CL06"]["copy"], result["one_hop"])
            self.assertLess(result["CL06"]["sham"], result["one_hop"])

    def test_clamped_copy_uses_only_weights(self):
        for split in self.tables:
            facts = self.tables[split][0]
            banks = write(facts, Random("CL-v1/" + split + "/0/teach"), Pulse())
            copy = frozen_copy(banks["clr"])
            self.assertEqual(responses(copy), facts)
            for layer in banks["clr"]:
                for row in layer:
                    row[:] = [0] * N
            self.assertEqual(responses(copy), facts)
            self.assertFalse(any(v is not None for row in responses(banks["clr"]) for v in row))

    def test_supplied_order_and_order_blind_ceilings(self):
        for name, tables in self.tables.items():
            counts = Counter()
            for facts in tables:
                ordered_counts(facts, facts, counts)
            recorded = self.report["panels"][name]["CL04"]
            self.assertEqual(counts["ordered_exact"], recorded["paths"])
            self.assertEqual(
                counts["same_two_hop"] + counts["pairs"], recorded["order_blind_two_final_cap"]
            )
            self.assertEqual(
                counts["order_blind_oracle_final"], recorded["order_blind_oracle_final"]
            )
            self.assertLess(counts["order_blind_oracle_final"], counts["ordered_final"])

    def test_replay_rejects_changed_counts_and_structure(self):
        verify({"t": 3.125}, {"t": 3.125 + 1e-13})
        for bad in (None, True, 0, 1.0, [], {"n": 1, "extra": 0}):
            with self.assertRaises(ValueError):
                verify({"n": 1}, {"n": bad})
        with self.assertRaises(ValueError):
            verify([1, 2], [1])
        with self.assertRaises(ValueError):
            verify({"t": 1.0}, {"t": float("nan")})
        with self.assertRaises(ValueError):
            verify({"x": 0}, {"x": 0, "y": 1})

    def test_query_and_coordinate_checks(self):
        with self.assertRaises(ValueError):
            read([0.1] * N, [0])
        with self.assertRaises(ValueError):
            remap([new_bank(), new_bank()], [0] * N)
        with self.assertRaises(ValueError):
            write([[0] * N] * 2, Random(1), Pulse())
        with self.assertRaises(ValueError):
            Pulse().step(0.2, 0.3)

    def test_research_index_marks_scope(self):
        [row] = list(search(["coherence", "CL-06"], kind="measurements"))
        self.assertEqual(row["report"], "docs/residual/coherence-lattice/README.md")
        self.assertIn("sss_tests/test_coherence_lattice.py", row["tests"])
        self.assertIn("no trained checkpoint", row["axes"])


class InterventionTests(unittest.TestCase):
    def test_switches_and_independence(self):
        data = json.loads((BASE / "switch.json").read_text())
        verify(data, switch_controls())
        fine = switch_controls(1 / 128)
        primary = json.loads((BASE / "results.json").read_text())
        by_age = {r["age"]: r for r in primary["CL03"] if r["model"] == "clr" and not r["pruned"]}
        self.assertEqual(len(data["rows"]), 20)
        for row, twice in zip(data["rows"], fine["rows"], strict=True):
            origin = by_age[row["age"]]
            self.assertEqual(row["old"], SEED if row["reset_old"] else origin["old"])
            self.assertEqual(row["new"], SEED if row["reset_new"] else origin["new"])
            for key in ("cross", "half"):
                self.assertAlmostEqual(row[key], twice[key], places=6)
                if not (row["reset_old"] or row["reset_new"]):
                    self.assertEqual(row[key], origin[key])
            if row["reset_new"]:
                self.assertAlmostEqual(row["half"], 12.815523, places=5)
            else:
                self.assertEqual(row["half"], origin["half"])
            if row["reset_new"] and row["reset_old"]:
                self.assertEqual(row["cross"], 0)
            elif row["reset_new"] or row["reset_old"]:
                self.assertLess(row["cross"], origin["cross"])
        with self.assertRaises(ValueError):
            correction(0.01, 0.1)

    def test_recovery_by_integrating_reciprocal_growth(self):
        # Solve dt = d(log k) / (k'/k) with composite Simpson quadrature.
        # This uses no time steps, root bracketing or interpolation tables.
        def duration(k0, k1):
            n = 1024
            h = math.log(k1 / k0) / n

            def f(j):
                k = k0 * math.exp(j * h)
                return k / drift(k, 1.0)

            return (
                (f(0) + f(n) + math.fsum((4 if j % 2 else 2) * f(j) for j in range(1, n))) * h / 3
            )

        rows = json.loads((BASE / "switch.json").read_text())["rows"]
        for row in rows:
            new = row["new"]
            crossing = row["old"] * math.exp(-row["cross"] / 4)
            self.assertAlmostEqual(duration(new, crossing), row["cross"], places=6)
            self.assertAlmostEqual(duration(new, STEADY / 2), row["half"], places=6)

    def test_chart_matches_aggregates(self):
        svg, expected = measurements()
        self.assertEqual(svg, (BASE / "reversal.svg").read_text(encoding="utf-8"))
        self.assertIn("CL-03", ET.fromstring(svg).find("{http://www.w3.org/2000/svg}desc").text)
        page = (BASE / "index.html").read_text(encoding="utf-8")
        payload = page.split("const stored=")[1].split(";", 1)[0]
        verify(json.loads(payload), expected)
        self.assertEqual(len(expected["charts"]), 10)
        with self.assertRaises(ValueError):
            timeline([{"model": "ema", "age": 64, "pruned": False}])

    def test_noise_control_at_matched_read_time(self):
        scans = json.loads((BASE / "durations.json").read_text())
        pos = scans["silence"].index(8)
        writers = ("clr", "centered_count")
        for method in writers:
            self.assertEqual(scans["durations"][method], 2)
            self.assertEqual(scans["fresh"]["delay_eight"][method][pos], 1150)
        self.assertEqual(scans["fresh"]["common_one"]["centered_count"][pos], 1089)
        self.assertEqual(scans["fresh"]["common_one"]["clr"][pos], 1090)
