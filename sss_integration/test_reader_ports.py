import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.records import file_sha256
from .reader_ports import run


class Grounding(unittest.TestCase):
    def test_smoke_design_and_controls(self):
        with TemporaryDirectory() as root:
            designs = []
            for arch in ("sequence_on", "packet_on"):
                for curriculum in ("grounded", "control"):
                    folder = Path(root)/(arch+curriculum)
                    result = run(folder, 7510, arch, curriculum, "cpu", mini=True)
                    designs.append(result["design"])
                    self.assertEqual(json.loads((folder/"run.json").read_bytes()), result)
                    self.assertEqual(file_sha256(folder/"endpoint.pt"), result["sha256"])
                    saved = torch.load(folder/"endpoint.pt", weights_only=True, map_location="cpu")
                    self.assertEqual(saved["cursor"], 4)
                    self.assertEqual(saved["model"], result["rows"][-1]["model"])
                    self.assertTrue(saved["opt"]["state"])
                    for row in result["rows"]:
                        self.assertNotIn("confirmation", row)
                        for p in row["validation"].values():
                            self.assertEqual(p["direct"]["wrong"]["exact"], 0)
                            self.assertEqual(p["direct"]["oracle"]["strict"], 8)
                            self.assertEqual(p["direct"]["helper"]["exact"], p["stages"][-1]["location"])
                            self.assertEqual(p["direct"]["native"]["exact"], p["stages"][-1]["top"])
                            self.assertEqual(p["copy"]["common"]["families"], 8)
            self.assertEqual(len({x["initial"] for x in designs}), 1)
            self.assertEqual(len({x["practice"][0] for x in designs}), 1)
            self.assertEqual(len({x["practice"][1] for x in designs}), 2)
            self.assertEqual(len({x["order"] for x in designs}), 1)
            self.assertEqual({x["tokens"] for x in designs}, {352})
            for seed, cell in ((7510, "packet_off"), (7511, "sequence_on")):
                with self.assertRaises(ValueError):
                    run(Path(root)/"invalid", seed, cell, "control", "cpu", mini=True)
