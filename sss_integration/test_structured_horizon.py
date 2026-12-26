from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.structured_schedule import stream
from sss.suites.ascii_school.structured_teaching import copy_group, panels
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .structured_horizon import batches, restore, run, snapshot, store
from .structured_smoke import train
from .structured_teaching import Learner, batch


class Horizon(unittest.TestCase):
    def test_practice_alignment(self):
        items = [g["original"] for g in panels(24, 0)["practice"]]
        data = bytearray(b"".join(bytes((*e.tokens(), e.value)) for e in items))
        for copy in (True, False):
            x = batches(data, list(range(24)), copy, "cpu")
            y = [copy_group(e)["original"] for e in items] if copy else items
            self.assertTrue(full_match(x[0], batch(y[:8], "cpu")))

    def test_split_and_resume(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            packed = path / "practice"
            data = stream()
            packed.write_bytes(b"".join(next(data) for _ in range(24))*32)
            args = packed, "packet_on", "repeat", 7311, "cpu"
            a = run(path/"a", *args, mini=True)
            run(path/"b", *args, mini=True, until=3)
            p = path/"b"/"restart.pt"
            with self.assertRaisesRegex(ValueError, "Wrong checkpoint"):
                run(path/"b", *args, mini=True, resume=(p, "bad"))
            b = run(path/"b", *args, mini=True, resume=(p, file_sha256(p)))
            self.assertEqual([e["step"] for e in b["overhead"] if "save_s" in e], [1, 3, 5])
            self.assertFalse(p.exists())
            for u, v in zip(a["rows"], b["rows"], strict=True):
                for key in ("model", "practice", "correct", "groups", "locator"):
                    self.assertEqual(u[key], v[key])
            for k in ("net", "opt", "cpu", "cursor"):
                left, right = [torch.load(path/name/"endpoint.pt", weights_only=True)[k] for name in ("a", "b")]
                self.assertTrue(full_match(left, right))

    def test_same_start_forks(self):
        def model():
            net = Learner(True, 32, 64, 4, 4)
            net.taught = True
            return net, torch.optim.AdamW(net.parameters(), foreach=False)
        net, opt = model()
        examples = [g["original"] for g in panels(24, 0)["practice"][:8]]
        train(net, opt, batch(examples, "cpu"))
        design = dict(cell="packet_on", fork="main", order="a")
        record = dict(design=design, rows=[dict(step=768, model=identity(net))])
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"parent.pt"
            h = store(path, snapshot(net, opt, design, record, "cpu"))
            for fork in ("answer_keep", "answer_reset", "teach_reset"):
                child, adam = model()
                target = dict(design, fork=fork)
                result = restore(path, h, child, adam, target, True, "cpu")
                self.assertEqual(identity(net), identity(child))
                self.assertEqual(result["parent"], h)
                self.assertEqual(bool(adam.state), fork == "answer_keep")
                with self.assertRaisesRegex(ValueError, "Changed design"):
                    restore(path, h, child, adam, dict(target, order="b"), True, "cpu")
