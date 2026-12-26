from copy import deepcopy
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_ordered import FOLDS, order
from tools.residual.reader_ordered import census, dependency, design, retained, schedule


class OrderedAudit(unittest.TestCase):
    def test_masks_and_order(self):
        left, right = [0]*576, [0]*576
        for i in (0, 10, 11, 12, 575):
            left[i] = 1
        for i in (0, 10, 12, 26, 575):
            right[i] = 1
        self.assertEqual(retained(left, right), [2, 1]+[0]*45+[1])
        for bad in (right[:-1], right*2, [False]*576, [2]*576):
            with self.assertRaises(ValueError):
                retained(left, bad)
        self.assertEqual(schedule(1), [(7612, "packet_answer"), (7613, "packet_trace"),
                                       (7614, "packet_both")])
        self.assertEqual(len(set(schedule(16))), 48)
        with self.assertRaises(ValueError):
            schedule(17)

    def test_graphs(self):
        data = tables()
        pins = set()
        for fold in FOLDS:
            reference, values = design(data, 7612, fold)
            pins.add(reference["practice"])
            self.assertEqual(reference["order"], digest(order(7612)))
            self.assertEqual(len(values), 6)
            for _, a, b, joint, repeat in values:
                self.assertLessEqual(joint, min(a, b))
                self.assertGreaterEqual(repeat, 0)
            base, sizes, repeated = census(data, fold)["validation"]
            self.assertEqual(base, 576)
            self.assertEqual(sum(sizes.values()), 576)
            if fold in ("AB", "BA"):
                self.assertEqual(repeated["omitted"], 0)
            else:
                self.assertGreater(repeated["omitted"], 0)
        self.assertEqual(len(pins), 4)

    def test_dependency_bounds(self):
        row = dict(first_miss=dict(n=1, exact=0), second_miss=dict(n=2, exact=1), both=dict(n=3, exact=2))
        parts = dict(native=row, helper=deepcopy(row))
        stages = [{}, dict(native=[5, 1], helper=[5, 1]), dict(native=[0, 4], helper=[0, 4]), dict(exact=3)]
        dependency(parts, stages, 6)
        for k in ("n", "exact"):
            bad = deepcopy(parts)
            bad["helper"]["first_miss"][k] += 1
            with self.assertRaises(ValueError):
                dependency(bad, stages, 6)
        stages[2]["native"][1] = 5
        with self.assertRaises(ValueError):
            dependency(parts, stages, 6)

    def test_first_two_ba_rotations(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_ordered import audit, controls_pass

        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/BA2.jsonl"
        self.assertEqual(file_sha256(path), "84ebc54059b20eb3507e444a688a29ebaceb738285574ed75410a91724c1a316")
        runs = [json.loads(x) for x in path.read_bytes().splitlines()]
        self.assertEqual(audit(runs, "BA", 2), {})
        self.assertTrue(all(controls_pass(r) for r in runs))
        for run in runs:
            self.assertEqual(sum(run["retention"]), 0)
            for panel in run["rows"][-1]["scores"].values():
                for cell in panel["cells"].values():
                    self.assertEqual(cell["stages"][-1]["strict"], 0)
        omitted = runs[2]["rows"][-1]["scores"]["validation"]["cells"]["omitted"]
        self.assertEqual(omitted["dependency"]["native"]["second_miss"], dict(n=568, exact=48))
        self.assertEqual(omitted["stages"][-1]["common"]["relevant"]["both"], 0)

    def test_next_two_ba_rotations(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_ordered import audit, controls_pass

        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        added = root/"BA-rotation4.jsonl"
        self.assertEqual(file_sha256(added), "80ec91b9f111966504079674cd8c4e3362d903ab1d2533e57d5c0508285e659a")
        runs = [json.loads(x) for p in (root/"BA2.jsonl", added) for x in p.read_bytes().splitlines()]
        self.assertEqual(audit(runs, "BA", 4), {})
        self.assertEqual(len(runs), 12)
        for r in runs[6:]:
            self.assertTrue(controls_pass(r))
            self.assertEqual(sum(r["retention"]), 0)
            for split in r["rows"][-1]["scores"].values():
                self.assertTrue(all(c["stages"][-1]["strict"] == 0 for c in split["cells"].values()))
        rows = [v["scores"]["validation"]["cells"]["omitted"] for v in runs[7]["rows"]]
        self.assertEqual([r["stages"][1]["native"][0] for r in rows], [32, 46, 377, 504, 280, 576, 477])
        self.assertEqual([r["stages"][2]["native"][1] for r in rows], [16, 0, 49, 21, 0, 0, 0])
        self.assertEqual(rows[-1]["stages"][-1]["common"]["distinct"], 1)

    def test_six_ba_rotations(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_ordered import audit, controls_pass

        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        files = [root/f"BA{k}.jsonl" for k in ("2", "-rotation4", "-rotation6")]
        self.assertEqual(file_sha256(files[-1]), "7c6b8450b86773a2913201d027c14fdd803b26f69b12dcd721ec369438225e10")
        runs = [json.loads(line) for p in files for line in p.read_bytes().splitlines()]
        self.assertEqual(len(runs), 18)
        self.assertEqual(audit(runs, "BA", 6), {})
        for run in runs[12:]:
            self.assertTrue(controls_pass(run))
            self.assertEqual(sum(run["retention"]), 0)
            for split, n in (("practice", 2304), ("validation", 1728)):
                cells = run["rows"][-1]["scores"][split]["cells"]
                self.assertTrue(all(v["stages"][-1]["strict"] == 0 for v in cells.values()))
                if run["design"]["seed"] == 7612:
                    familiar = cells["familiar"]["stages"]
                    self.assertEqual(familiar[1]["native"][0], n)
                    self.assertEqual(familiar[-1]["exact"], n//12)
            omitted = run["rows"][-1]["scores"]["validation"]["cells"]["omitted"]
            common = omitted["stages"][-1]["common"]
            self.assertEqual(common["distinct"], 1)
            self.assertEqual(common["relevant"]["both"], 0)
            self.assertEqual(omitted["dependency"]["native"]["both"]["exact"], 0)

    def test_first_eight_ba_rotations(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_ordered import audit, controls_pass

        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        files = [root/f"BA{k}.jsonl" for k in ("2", "-rotation4", "-rotation6", "-rotation8")]
        self.assertEqual(file_sha256(files[-1]), "8922d600add7015c77df73a4234806513fab993d5090c6a130421cf1f3ef5649")
        runs = [json.loads(line) for p in files for line in p.read_bytes().splitlines()]
        self.assertEqual(len(runs), 24)
        zero = dict(delta=[0, 0, 0], low=0, high=0)
        self.assertEqual(audit(runs, "BA", 8), {
            f"{model}_both minus {arm}": zero for model in ("packet", "sequence")
            for arm in ("shift", "trace", "answer")})
        for run in runs:
            self.assertTrue(controls_pass(run))
            self.assertEqual(sum(run["retention"]), 0)
            for row in run["rows"]:
                for split in row["scores"].values():
                    self.assertTrue(all(c["stages"][-1]["strict"] == 0 for c in split["cells"].values()))
        omitted = [r["rows"][-1]["scores"]["validation"]["cells"]["omitted"] for r in runs[-6:]]
        common = [c["stages"][-1]["common"] for c in omitted]
        self.assertEqual([c["distinct"] for c in common], [1, 1, 4, 1, 1, 1])
        self.assertEqual(omitted[2]["dependency"]["native"]["both"], dict(n=7, exact=1))
        self.assertEqual(common[2]["relevant"], dict(pairs=1728, both=3, flips=664))
        self.assertEqual(common[2]["nuisance"], dict(pairs=1152, both=38, flips=626))
