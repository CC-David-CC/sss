"""Exercise the frozen snapshot reader with manufactured CPU weights only."""

from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import torch

from . import position_run as run
from .test_position import positional


def fake(step=9216):
    model = positional()
    name = run.identity(model)
    r = dict(experiment="E2", arm="binary", size=30451712, seed=7613,
             parent="1"*64, bank="2"*64, order="3"*64, protocol="4"*64)
    meta = dict(seed=r["seed"], parent=r["parent"], bank=r["bank"], arm=r["arm"],
                matched_order=r["order"], reader_parameters=r["size"], controller_parameters=24648)
    snapshot = dict(version=1, settings=run.SETTINGS, policy=model.state_dict(),
                    identity=r, step=step, cursor=8*step, model=name)
    buf = BytesIO()
    torch.save(snapshot, buf)
    data = buf.getvalue()
    meta["models"] = {str(step): dict(pin=sha256(data).hexdigest(), model=name)}
    return data, meta


class Reading(unittest.TestCase):
    def test_valid_frozen(self):
        data, meta = fake()
        before = torch.get_rng_state()
        loaded = run._open(data, 7613, 9216, meta)
        self.assertTrue(torch.equal(torch.get_rng_state(), before))
        self.assertFalse(loaded.training)
        self.assertTrue(all(not p.requires_grad for p in loaded.parameters()))
        self.assertEqual(run.identity(loaded), meta["models"]["9216"]["model"])

    def test_reject_content_before_unpickling(self):
        data, meta = fake()
        with patch.object(run.torch, "load", side_effect=AssertionError("Unexpected load")):
            with self.assertRaises(ValueError):
                run._open(data+b"x", 7613, 9216, meta)

    def test_reject_identity_and_clock_changes(self):
        data, meta = fake()
        for key in ("seed", "parent", "matched_order", "bank", "reader_parameters", "controller_parameters", "arm"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                run._open(data, 7613, 9216, dict(meta, **{key: None}))
        with self.assertRaises(ValueError):
            run._open(data, 7612, 9216, meta)
        with self.assertRaises(ValueError):
            run._open(data, 7613, 12288, dict(meta, models={"12288": meta["models"]["9216"]}))
        other = deepcopy(meta)
        other["models"]["9216"]["model"] = "0"*64
        with self.assertRaises(ValueError):
            run._open(data, 7613, 9216, other)

    def test_no_repeated_or_partial_inputs(self):
        data, meta = fake()
        pin = meta["models"]["9216"]["pin"]
        owner = (7613, 9216, meta)
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)/"fixture.pt"
            p.write_bytes(data)
            alias = p.with_suffix(".alias")
            alias.symlink_to(p)
            with patch.object(run, "references", return_value={pin: owner, "0"*64: owner}):
                for labels in ((p,), (p, p), (p, alias)):
                    with self.assertRaises(ValueError):
                        run.collect(labels)
            with patch.object(run, "references", return_value={pin: owner}):
                # This toy policy cannot reproduce the observed calls.
                with self.assertRaisesRegex(ValueError, "Native action mismatch"):
                    run.collect([p])


if __name__ == "__main__":
    unittest.main()
