"""No trained tensors. Test both archive layouts and real encoded development inputs."""

from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import unittest

import torch

from sss.suites.ascii_school.reader_address import tables
from .dnpa_probe import identity
from .reader_ba_frozen import direct, reference, restore
from .reader_compose import Composer
from .reader_compose_eval import evaluate, prepare


class Frozen(unittest.TestCase):
    def test_reference(self):
        for cell in ("packet_route", "sequence_trace"):
            public = reference(7613, cell, [])
            self.assertEqual(public["design"]["cell"], cell)
            self.assertEqual(public["rows"][-1]["step"], 2304)
        for cell in ("packet_route", "packet_answer"):
            with self.assertRaises(ValueError):
                reference(7613, cell, ["a", "b"])

    @staticmethod
    def fixture(cell):
        net = Composer(cell.startswith("packet"), 32, 64, 4, 8)
        single = cell.endswith("route")
        n, group = (1152, "familiar") if single else (576, "omitted")
        cfg = dict(cell=cell, parameters=sum(p.numel() for p in net.parameters()))
        rows = []
        for step, flags in ((2016, [1, 0]+[0]*(n-2)), (2304, [1, 1]+[0]*(n-2))):
            final = dict(strict=sum(flags), common=dict(families=n))
            part = dict(stages=[final], groups=flags)
            rows.append(dict(step=step, model=identity(net), scores={"validation": {"cells": {group: part}}}))
        raw = dict(design=cfg, rows=rows)
        public = deepcopy(raw)
        for row in public["rows"]:
            part = row["scores"]["validation"]["cells"][group]
            del part["groups"]
        part["change"] = dict(retained=1, gained=1, lost=0)
        public["retention"] = [1]+[0]*47
        buffer = BytesIO()
        torch.save(dict(model=identity(net), cursor=2304, net=net.state_dict(), design=cfg, run=raw), buffer)
        data = buffer.getvalue()
        public["sha256"] = sha256(data).hexdigest()
        return data, public

    def test_endpoint_pins(self):
        with torch.random.fork_rng(devices=[]):
            for cell in ("packet_route", "sequence_trace"):
                data, public = self.fixture(cell)
                net, expected = restore(BytesIO(data), len(data), public, miniature=True)
                self.assertFalse(net.training)
                self.assertFalse(any(p.requires_grad for p in net.parameters()))
                self.assertEqual(identity(net), public["rows"][-1]["model"])
                self.assertIn("validation", expected)
                for bad in (data+b"x", data[:-1], b"0"+data[1:]):
                    with self.assertRaisesRegex(ValueError, "Archive mismatch"):
                        restore(BytesIO(bad), len(data), public, miniature=True)
                with self.assertRaisesRegex(ValueError, "Invalid size"):
                    restore(BytesIO(data), len(data), public)
                with self.assertRaisesRegex(ValueError, "readings differ"):
                    restore(BytesIO(data), len(data), dict(public, retention=[0]*48), miniature=True)
                public["rows"][-1]["step"] += 1
                with self.assertRaisesRegex(ValueError, "Different endpoint"):
                    restore(BytesIO(data), len(data), public, miniature=True)

    def test_direct_replay(self):
        data = {"practice": tables()["practice"][:2]}
        single = prepare(data, True)
        double = prepare(data, False)
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(7615)
            for packet in (True, False):
                net = Composer(packet, 32, 64, 4, 8).eval()
                expected = evaluate(net, single, "cpu")["practice"]
                report = direct(net, single["practice"], double["practice"], expected)
                counts = list(report["cells"].values())
                c = expected["cells"]["familiar"]["stages"][-1]["exact"]
                self.assertEqual(sum(s["correct"]["exact"] for s in counts), 2*c)
                self.assertEqual(sum(s["wrong_oracle"] for s in counts), 2*c)
                for s, n in zip(counts, (72, 24), strict=True):
                    self.assertLessEqual(s["wrong_oracle"]+s["wrong"]["exact"], n)
                    paired = s["wrong_to_correct"]["views"]["original"]
                    self.assertEqual(paired["n"], n)
                    self.assertEqual(paired["rescued"]-paired["lost"], s["correct"]["exact"]-s["wrong"]["exact"])
                expected["cells"]["familiar"]["groups"][0] ^= 1
                with self.assertRaisesRegex(ValueError, "replay mismatch"):
                    direct(net, single["practice"], double["practice"], expected)
