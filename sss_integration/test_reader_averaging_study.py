from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.reader_averaging_study import METHODS
from sss.suites.ascii_school.reader_substeps import panels
from .dnpa_regularization import full_match
from .reader_averaging import draws, encode, step, replicas
from .reader_averaging_eval import evaluate, prepare, stopped
from .reader_averaging_state import begin, read_parent, resume
from .reader_averaging_study import run
from .reader_compose_eval import infer
from .reader_substeps_eval import probe
from .structured_horizon import file_sha256, snapshot


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        nets, opts = replicas(7612, METHODS[0], "cpu", True)
        banks = [encode(v[:16], "cpu") for v in draws(7612)]
        for i in range(2):
            step(nets, opts, METHODS[0], banks, i)
        opts[0].param_groups[0]["lr"] = .0003
        cls.parent = deepcopy(snapshot(nets[0], opts[0], {"fixture": True},
                                       {"rows": [{"step": 2}]}, "cpu"))

    def test_source_and_native_parity(self):
        net = begin(self.parent, 7612, METHODS[0], "cpu", True)[0][0].eval()
        tests, _ = prepare({"fresh": panels()["fresh"][:1]})
        measured = probe(net, tests[:2], "cpu", True)
        x, op, y = tests[1]["fresh"][0][:3]
        with torch.inference_mode():
            expected = infer(net, x[:32], op[:32])["outputs"][:, -1]
        pred, _ = stopped(net, x, op, y, "cpu")
        self.assertTrue(torch.equal(pred[:32], expected))
        data, flags = evaluate(net, tests, "cpu", source=measured)
        for m in data.values():
            self.assertEqual(m["source"]["exact"], m["count"]["exact"])
            self.assertEqual(m["source"]["strict"], m["count"]["strict"])
            self.assertEqual(m["source"]["transition"]["lost"], 0)
        self.assertEqual(data["fresh/omitted"]["n"], 12)
        self.assertIn("renamed", flags["fresh/familiar"])
        self.assertNotIn("renamed", flags["fresh/26"])
        self.assertEqual(data["fresh/29"]["n"], 24)
        with self.assertRaises(ValueError):
            evaluate(net, tests, "cpu", prior={**flags, "invalid": {}})

    def test_inherited_clocks(self):
        with TemporaryDirectory() as folder:
            file = Path(folder)/"wrong.pt"
            file.write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                read_parent(file, 7612)
        bad = deepcopy(self.parent)
        bad["cursor"] += 1
        with self.assertRaises(ValueError):
            begin(bad, 7612, METHODS[0], "cpu", True)
        _, opts, start = begin(self.parent, 7612, METHODS[1], "cpu", True)
        self.assertEqual(len(set(start["histories"])), 1)
        self.assertEqual(3, len(opts))
        self.assertTrue(all(full_match(o.state_dict(), self.parent["opt"]) for o in opts))

    def test_first_agreement_private_moments_and_restart(self):
        baselines = []
        for method in METHODS:
            with self.subTest(method=method), TemporaryDirectory() as folder:
                a, b = Path(folder)/"a", Path(folder)/"b"
                ref, _ = run(a, self.parent, 7612, method, "cpu", until=4, mini=True)
                partial, seal = run(b, self.parent, 7612, method, "cpu", until=2, mini=True)
                self.assertFalse((b/"run.json").exists())
                cfg = ref["design"]
                restart = b/"restart.pt"
                self.assertEqual(seal, file_sha256(restart))
                self.assertEqual(len(set(partial["rows"][-1]["pins"]["histories"])),
                                 1 if method == METHODS[0] else 3)
                with self.assertRaises(ValueError):
                    resume(restart, "ff"*32, cfg, "cpu")
                with self.assertRaises(ValueError):
                    resume(restart, seal, {**cfg, "seed": 7614}, "cpu")
                if method == "mean_delta":
                    copy = torch.load(restart, weights_only=True)
                    bad = Path(folder)/"bad.pt"
                    other = copy["other"]
                    for broken in (other[:1], other[::-1]):
                        torch.save(dict(copy, other=broken), bad)
                        with self.assertRaises(ValueError):
                            resume(bad, file_sha256(bad), cfg, "cpu")
                split, _ = run(b, self.parent, 7612, method, "cpu", until=4, pin=seal, mini=True)
                self.assertLessEqual(ref["agreement"], 2.e-7)
                self.assertEqual(split["split"], ref["split"])
                self.assertEqual(split["rows"][1]["pins"], ref["split"])
                self.assertTrue(full_match(split["flags"], ref["flags"]))
                for x, y in zip(split["rows"], ref["rows"], strict=True):
                    for name in ("pins", "metrics", "clipped", "answer_loss"):
                        self.assertEqual(x.get(name), y.get(name))
                self.assertEqual(split["rows"][-1]["step"], 6)
                self.assertNotIn("flags", json.loads((b/"run.json").read_text()))
                baselines.append(ref["rows"][0]["metrics"])
                with self.assertRaises(ValueError):
                    run(b, self.parent, 7612, method, "cpu", until=4, pin=seal, mini=True)
        self.assertEqual(baselines[0], baselines[1])
