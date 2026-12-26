import unittest
from itertools import product

from sss.suites.ascii_school.reader_factors import CELLS, SEEDS, schedule
from tools.residual.reader_factors import components, estimate


class Factors(unittest.TestCase):
    def test_schedule(self):
        rows = schedule(8)
        self.assertEqual(len(rows), 24)
        self.assertEqual(set(rows), {(i, j, k) for i, j, k in product(SEEDS, SEEDS, CELLS) if i != j})
        self.assertEqual(rows[:3], [(7612, 7613, "packet_route"), (7613, 7614, "packet_route_shift"),
                                    (7614, 7612, "sequence_route")])
        self.assertEqual(schedule(4), rows[:12])
        for bad in (0, 9, False):
            with self.assertRaises(ValueError):
                schedule(bad)

    def test_main_effects_and_controls(self):
        zero = {k: [0]*48 for k in product(SEEDS, repeat=2)}
        variation = {(i, j): [12*SEEDS.index(i)]*48 for i, j in zero}
        result = estimate(variation, zero, True)
        self.assertEqual(result["lead"], "initial")
        self.assertAlmostEqual(result["components"]["initial"], 1/6)
        self.assertEqual(result["components"]["interaction"], 0)
        self.assertFalse(result["reliable"])
        self.assertIsNone(estimate(variation, zero, False)["lead"])
        swapped = {(j, i): v for (i, j), v in variation.items()}
        self.assertEqual(estimate(swapped, zero, True)["lead"], "order")
        flat = estimate({k: [24]*48 for k in zero}, zero, True)
        self.assertIsNone(flat["lead"])
        self.assertTrue(flat["reliable"])

    def test_shared_table_draws_interaction_and_missing_cells(self):
        values = {(i, j): [24*(i == j), 0]*24 for i, j in product(SEEDS, repeat=2)}
        negative = {k: [0]*48 for k in values}
        result = estimate(values, negative, True)
        self.assertEqual(result["interval"], [0., 0.])
        self.assertAlmostEqual(result["components"]["interaction"], 1/18)
        self.assertIsNone(result["lead"])
        values.pop((7612, 7613))
        with self.assertRaises(ValueError):
            estimate(values, negative, True)
        with self.assertRaises(ValueError):
            components([[0]*3]*2)

    def test_first_two_rotations_against_original_starts(self):
        import json
        from pathlib import Path

        from sss.records import file_sha256
        from tools.residual.reader_factors import audit, controls_pass

        directory = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        paths = [directory/"address1.jsonl"]+[directory/f"rotation{j}.jsonl" for j in range(2, 11)]
        reference = [json.loads(line) for p in paths for line in p.read_bytes().splitlines()]
        path = directory/"factors2.jsonl"
        self.assertEqual(file_sha256(path), "576121b74a14f09462c338fe279939fd8ebbdb14e1eb9466fd46eab3cf455f11")
        rows = list(map(json.loads, path.read_bytes().splitlines()))
        self.assertEqual(audit(reference, rows, 2), {})
        self.assertTrue(all(controls_pass(r) for r in rows))
        self.assertEqual([sum(r["retention"]) for r in rows], [422, 0, 0, 519, 9, 0])
        last = [r["rows"][-1]["scores"]["validation"]["cells"]["familiar"] for r in rows]
        self.assertEqual([r["stages"][-1]["strict"] for r in last], [684, 0, 0, 1141, 340, 0])
        self.assertEqual(last[3]["change"], dict(retained=519, lost=7, gained=622))
        self.assertEqual(last[4]["change"], dict(retained=9, lost=30, gained=331))
        self.assertEqual(last[4]["stages"][1]["native"][0], 26)
        rows[0]["design"]["initial"] = rows[1]["design"]["initial"]
        with self.assertRaises(ValueError):
            audit(reference, rows, 2)
