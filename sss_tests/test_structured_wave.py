import json
import unittest

from sss.records import file_sha256
from tools.residual.structured_wave import PUBLIC, audit, schedule


class FrozenWave(unittest.TestCase):
    def test_whole_rotation(self):
        cells = [cell for block in range(1, 9) for cell in schedule(block)]
        self.assertEqual(len(set(cells)), 24)
        for seed in (7311, 7312, 7313):
            self.assertEqual(sum(x[0] == seed for x in cells), 8)
        with self.assertRaises(ValueError):
            schedule(9)

    def test_confirmation_and_binding(self):
        path = PUBLIC.with_name("wave.jsonl")
        self.assertEqual(file_sha256(path), "7628ad19ef2c8af4344353507175c7e74903e12a11c7877e34f88967959d5ea8")
        runs = list(map(json.loads, path.read_bytes().splitlines()))
        audit(runs)
        self.assertEqual([r["sustained"]["new"] for r in runs], [46, 0, 0])
        points = [r["fresh"] for r in runs]
        self.assertEqual([p["stages"][-1]["groups"] for p in points], [96, 0, 0])
        self.assertEqual([p["locator"][-1]["locations"]["trace"]["all_rows"] for p in points],
                         [96, 74, 96])
        self.assertEqual(points[2]["stages"][-1]["common"]["most_common"], 768)
        points[0]["model"] = points[2]["model"]
        with self.assertRaisesRegex(ValueError, "fresh assessment"):
            audit(runs)


    def test_early_zero_and_late_transfer(self):
        from xml.etree import ElementTree
        from tools.residual.structured_wave_plot import plot

        runs = list(map(json.loads, PUBLIC.with_name("wave.jsonl").read_bytes().splitlines()))
        run = next(r for r in runs if r["design"]["seed"] == 7311)
        self.assertEqual([r["step"] for r in run["rows"]],
                         [0, 96, 384, 768, 1536, 3072, 6144, 9216, 12288])
        self.assertEqual([r["stages"][-1]["groups"] for r in run["rows"]],
                         [0, 0, 0, 0, 0, 21, 47, 46, 48])
        self.assertEqual([r["location"][-1]["trace"]["strict"] for r in run["rows"]],
                         [0, 0, 48, 48, 48, 48, 48, 48, 48])
        self.assertEqual([r["stages"][-1]["exact"] for r in run["rows"]],
                         [0, 4, 4, 1, 5, 45, 48, 48, 48])
        self.assertEqual([r["first"] for r in run["rows"]], [0, 5, 4, 5, 8, 46, 48, 48, 48])
        self.assertEqual([run["fresh"]["controls"][k]["groups"]
                          for k in ("oracle", "blind", "permuted")], [96, 0, 0])
        svg = plot()
        ElementTree.fromstring(svg)
        self.assertEqual(PUBLIC.with_name("seed-7311.svg").read_text(), svg)

    def test_second_block_and_matched_new_stream(self):
        path = PUBLIC.with_name("wave2.jsonl")
        self.assertEqual(file_sha256(path), "029cd203614ccb1ee7663dd625b9854a38ae64e39c3fa42269694b8ccc3b0399")
        runs = list(map(json.loads, path.read_bytes().splitlines()))
        audit(runs, 2)
        first = list(map(json.loads, PUBLIC.with_name("wave.jsonl").read_bytes().splitlines()))
        audit(first)
        for name in ("seed", "initial", "order", "practice", "mode", "validation", "parameters"):
            self.assertEqual(first[1]["design"][name], runs[1]["design"][name])
        points = [r["fresh"] for r in runs]
        self.assertEqual([p["stages"][-1]["exact"] for p in points], [8, 8, 14])
        self.assertEqual([p["stages"][-1]["groups"] for p in points], [0, 0, 0])
        self.assertEqual([p["locator"][-1]["locations"]["trace"]["all_rows"] for p in points],
                         [96, 96, 0])
        self.assertEqual([p["stages"][-1]["common"]["most_common"] for p in points],
                         [768, 768, 126])
        with self.assertRaisesRegex(ValueError, "Wrong design"):
            audit(runs)

    def test_third_block_and_curriculum_pairs(self):
        by_arm = {}
        for b, name in enumerate(("wave.jsonl", "wave2.jsonl", "wave3.jsonl"), 1):
            path = PUBLIC.with_name(name)
            runs = list(map(json.loads, path.read_bytes().splitlines()))
            audit(runs, b)
            by_arm.update(zip(schedule(b), runs, strict=True))
        self.assertEqual(file_sha256(path), "94c410002a40b25efcbbec25955bfd71c40f0aefe8803ec119f9d21385f274d8")
        for seed, cell in ((7311, "packet_on"), (7312, "sequence_on")):
            a, b = [by_arm[seed, cell, mode] for mode in ("repeat", "new")]
            for k in ("practice", "initial", "validation"):
                self.assertEqual(a["design"][k], b["design"][k])
            self.assertEqual(a["rows"][1]["model"], b["rows"][1]["model"])
            self.assertNotEqual(a["rows"][2]["model"], b["rows"][2]["model"])
        for seed in (7311, 7312, 7313):
            p = by_arm[seed, "packet_on", "new"]["fresh"]
            self.assertEqual(p["locator"][-1]["locations"]["trace"]["all_rows"], 96)
            self.assertEqual(p["stages"][-1]["common"]["most_common"], 768)
            self.assertEqual(p["stages"][-1]["groups"], 0)
        self.assertEqual([r["fresh"]["stages"][-1]["exact"] for r in runs], [8, 8, 5])
        self.assertEqual([r["fresh"]["stages"][-1]["common"]["nuisance"]["flips"] for r in runs],
                         [0, 257, 152])
