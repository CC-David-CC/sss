from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import torch

from sss.records import file_sha256
from .dnpa_regularization import full_match
from .reader_context_depth import census, encode, initialized, inputs, run


class LongerContext(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.data = inputs()

    def test_restart_in_both_orders(self):
        for cell in ("grouped-open8", "mixed-single"):
            with TemporaryDirectory() as d, patch(
                    "sss_integration.reader_context_depth.inputs", return_value=self.data):
                a, b = Path(d)/"a", Path(d)/"b"
                continuous = run(a, cell, 7613, "cpu", mini=True)
                parent = run(b, cell, 7613, "cpu", until=2, mini=True)
                self.assertFalse((b/"run.json").exists())
                self.assertEqual(len(continuous["rows"][-1]["probes"]), 17)
                sealed = b/"seal-2.json"
                saved = sealed.read_bytes()
                sealed.write_text("{}")
                with self.assertRaises(ValueError):
                    run(b, cell, 7613, "cpu", resume=parent["checkpoint"], mini=True)
                sealed.write_bytes(saved)
                seal = parent["checkpoint"]
                for arm, seed, wanted in ((cell, 7613, "0"*64), (cell, 7612, seal),
                                          ("grouped-open2", 7613, seal)):
                    with self.assertRaises(ValueError):
                        run(b, arm, seed, "cpu", resume=wanted, mini=True)
                    self.assertEqual(file_sha256(b/"restart.pt"), seal)
                resumed = run(b, cell, 7613, "cpu", resume=seal, mini=True)
                self.assertEqual(resumed["resumed_at"], 2)
                self.assertTrue((b/"run.json").is_file())
                for r in (resumed, continuous):
                    for row in r["rows"]:
                        del row["train_s"], row["eval_s"]
                self.assertEqual(continuous["rows"], resumed["rows"])
                left, right = [torch.load(p/"restart.pt", weights_only=True) for p in (a, b)]
                for k in ("net", "opt", "cpu", "cursor", "model"):
                    self.assertTrue(full_match(left[k], right[k]))
                self.assertTrue(full_match(left["run"]["flags"], right["run"]["flags"]))
                with self.assertRaises(ValueError):
                    run(b, cell, 7613, "cpu", resume=resumed["checkpoint"], mini=True)

    def test_unassisted_measurement(self):
        bank = encode(self.data[1][:40], "cpu")
        net, _ = initialized(7612, False, "cpu", True)
        first, flags = census(net, bank)
        self.assertEqual(flags.shape, (2, 40))
        second, _ = census(net, bank, ~flags)
        for metric, k in (("answers", "exact"), ("location", "row")):
            self.assertEqual(second[metric], dict(kept=0, lost=40-first[k],
                                                  gained=first[k], neither=0))
        self.assertLessEqual(first["row"], min(first["key"], first["relation"]))
        self.assertLessEqual(first["row_and_exact"], min(first["row"], first["exact"]))
        with self.assertRaises(ValueError):
            census(net, bank, flags[:, :-1])
