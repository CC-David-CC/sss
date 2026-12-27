import unittest

import torch

from sss.suites.ascii_school.reader_substeps import panels
from .reader_compose import Composer
from .reader_substeps_eval import paths, prepare_tests, probe, records, selection


class FreeCalls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prepared = prepare_tests({"practice": panels()["practice"][:2]})
        cls.one, cls.two = (d["practice"] for d in cls.prepared)
        cls.answers = {p: records(cls.one[0], p)[1] for p in (26, 29, 30)}

    def test_solver_and_bad_first_calls(self):
        fields = selection(self.one, self.answers)
        self.assertEqual(sum(c["both"] for c in fields.values()), 48)
        for p in (26, 30):
            scores = paths(self.one, self.two, self.answers, p)
            for label, n in (("familiar", 72), ("omitted", 24)):
                self.assertEqual(scores["free"][label]["both"], n)
                self.assertEqual(sum(scores["free"][label]["groups"]), n)
                self.assertEqual(scores["shift"][label]["exact"], 0)
            for i in range(2):
                wrong = self.answers[p].clone()
                wrong[:, i] = 31
                miss = paths(self.one, self.two, {**self.answers, p: wrong}, p)
                self.assertEqual(miss["free"]["omitted"]["exact"], 0)
                self.assertEqual(miss["free"]["familiar"]["valid"], 0)

    def test_conflicting_fields(self):
        swapped = {26: self.answers[26], 29: self.answers[30], 30: self.answers[29]}
        report = selection(self.one, swapped)
        self.assertGreater(report["conflict"]["n"], 0)
        self.assertEqual(report["conflict"]["both"], 0)
        self.assertEqual(report["coincide"]["both"], report["coincide"]["n"])

    def test_full_free_readings(self):
        for packet in (True, False):
            model = Composer(packet, 32, 64, 4, 8)
            report = probe(model, self.prepared, "cpu", True)["practice"]
            normal = probe(model, self.prepared, "cpu", False)["practice"]
            self.assertEqual(normal["fields"]["26"], report["fields"]["26"])
            for field in report["fields"].values():
                self.assertEqual(field["controls"]["solver"]["strict"], 48)
                self.assertEqual(field["controls"]["blind"]["strict"], 0)
                for block in field["stages"]:
                    parts = block["parts"]
                    self.assertEqual(block["exact"]+sum(parts[k] for k in
                                     ("symbol_only", "stop_only", "neither")), 48)
            self.assertEqual(len(report["native"]["cells"]["omitted"]["groups"]), 24)


class Staged(unittest.TestCase):
    def test_restart_measure_and_save(self):
        from hashlib import sha256
        from io import BytesIO
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from .reader_substeps import run

        with TemporaryDirectory() as root, BytesIO() as output:
            item = run(Path(root)/"first", 7612, "packet", output, "cpu", mini=True)
            self.assertEqual(item["sha256"], sha256(output.getvalue()).hexdigest())
            output.seek(0)
            saved = torch.load(output, weights_only=True, map_location="cpu")
            self.assertEqual(saved["cursor"], 2)
            self.assertEqual(saved["model"], item["design"]["restart"]["model"])
            self.assertEqual(saved["run"]["rows"], item["rows"])
            self.assertEqual({int(s["step"]) for s in saved["opt"]["state"].values()}, {2})
