from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import torch

from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from . import reader_substeps_order_replay as replay


class ReferenceReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.net = replay.initialized(7612, True, "cpu", True)[0].eval()
        cls.data = replay.prepare({k: v[:2] for k, v in replay.panels().items()}, False)

    def test_original_hits_not_group_hits(self):
        # A constant answer with a valid stop wins some originals but cannot pass a key edit.
        def constant(module, args, stages):
            logits = stages[-1][0]
            logits.zero_()
            logits[:, 0, PAYLOAD] = 1.
            if logits.size(1) == 2:
                logits[:, 1, STOP] = 1.

        net = self.net
        model, rng = replay.identity(net), torch.get_rng_state()
        with net.register_forward_hook(constant):
            expected = replay.evaluate(net, self.data, "cpu", trace_dependency=True)
            got = replay.originals(net, self.data, "cpu", expected)
        self.assertEqual(model, replay.identity(net))
        self.assertTrue(torch.equal(rng, torch.get_rng_state()))
        self.assertEqual(got.keys(), self.data.keys())
        for panel, (bank, strata, *_) in self.data.items():
            for name, n in (("familiar", 72), ("omitted", 24)):
                flags = got[panel][name]
                rows = strata[name][1][:, 0]
                self.assertEqual(len(flags), n)
                self.assertEqual(flags, (bank[2][rows, 0] == PAYLOAD).int().tolist())
                self.assertEqual(sum(flags), n//12)
                self.assertFalse(any(expected[panel]["cells"][name]["groups"]))

    def test_archive_and_replay_disagree(self):
        data = {"fresh": self.data["fresh"]}
        expected = replay.evaluate(self.net, data, "cpu", trace_dependency=True)
        changed = deepcopy(expected)
        changed["fresh"]["cells"]["familiar"]["stages"][-1]["stop"] = -1
        with self.assertRaisesRegex(ValueError, "Native replay drift"):
            replay.originals(self.net, data, "cpu", changed)
        generate = replay.generate

        def wrong_stop(*args):
            tokens, *rest = generate(*args)
            tokens[0, 1] = -1
            return tokens, *rest

        with patch.object(replay, "generate", wrong_stop), self.assertRaisesRegex(ValueError, "Free token"):
            replay.originals(self.net, data, "cpu", expected)

    def test_reference_identity(self):
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
        for seed, pin in replay.PARENTS.items():
            parent = json.loads((root/f"compare-{seed}-packet-staged-49152.json").read_bytes())
            parent["sha256"] = parent["archive"]["sha256"]
            with patch.object(torch, "__version__", parent["design"]["torch"]):
                replay.check_reference(parent, seed, pin, "cuda")
                with self.assertRaisesRegex(ValueError, "Wrong order"):
                    replay.check_reference(parent, seed, "0"*64, "cuda")
                parent["design"]["order"] = "0"*64
                with self.assertRaisesRegex(ValueError, "Wrong order"):
                    replay.check_reference(parent, seed, pin, "cuda")

    def test_no_overwrite(self):
        with TemporaryDirectory() as tmp:
            new = Path(tmp)/"flags"
            pin = replay.private_write(new, {"hits": [0, 1]})
            self.assertEqual(new.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                replay.private_write(new, {"hits": [1, 1]})
            self.assertEqual(sha256(new.read_bytes()).hexdigest(), pin)
            self.assertEqual(json.loads(new.read_bytes()), {"hits": [0, 1]})
