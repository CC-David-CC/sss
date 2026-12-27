"""Low-cost CPU forks with the same optimization and free-episode code as the 30M study."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import torch

from sss.records import digest
from sss.suites.episodic_memory.lexicon import LEX, packed
from sss.suites.episodic_memory.worlds import VERSION
from tools.residual.prepare_fields import prepare

from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .episodic_memory import BATCH, POINTS, learn, setup
from .episodic_probe import counts, fingerprint, flags, panels
from .field_continue import data_for, run
from .structured_horizon import snapshot, store


def source_for(root, arch):
    src = root / arch
    src.mkdir()
    net, opt = setup(arch, 7701, "cpu", True)
    old = panels(1)
    design = dict(
        version=VERSION,
        arch=arch,
        mode="compact",
        seed=7701,
        batch=BATCH,
        repeat=False,
        initial=identity(net),
        parameters=sum(p.numel() for p in net.parameters()),
        device="cpu",
        torch=str(torch.__version__),
        inputs=[("mini", "fixture")],
        panels=fingerprint(old),
        lex=digest(LEX),
        grid=list(POINTS),
        optimizer="story_dialogue.adam",
        warmup=128,
    )
    prior = dict(design=design, rows=[dict(step=0, model=identity(net))])
    batches, _ = data_for(root / "data", "ordinary", True)
    for i in range(2):
        learn(net, opt, batches[i], "cpu")
    net.eval()
    checks = flags(net, [packed(t, "compact") for _, t in old["atomic"]], "cpu")
    prior["rows"].append(
        dict(step=2, model=identity(net), scores=dict(atomic=counts(checks, old["atomic"])))
    )
    sha = store(src / "endpoint.pt", snapshot(net, opt, design, prior, "cpu"))
    (src / "run.json").write_text(json.dumps(dict(prior, checkpoint=sha)))
    return src


class FieldFork(TestCase):
    def test_restarts(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            prepare(root / "data", updates=16)
            src = source_for(root, "packet")

            def fork(name, stop, arm="together", **kw):
                return run(src, root / "data", root / name, "packet", arm, stop=stop, mini=True, **kw)

            prior = fork("part", 8)
            link = dict(resume=root / "part/endpoint.pt", pin=prior["checkpoint"])
            with self.assertRaisesRegex(ValueError, "Changed design"):
                fork("switched", 16, "apart", **link)
            with self.assertRaisesRegex(ValueError, "Nonincreasing"):
                fork("repeated", 8, **link)
            with self.assertRaisesRegex(ValueError, "Wrong checkpoint"):
                fork("unknown", 16, **dict(link, pin="0" * 64))
            resumed = fork("second", 16, **link)
            clean = fork("full", 16)
            self.assertNotIn("private", json.dumps(resumed))
            self.assertIn("kept_both", resumed["rows"][-1]["scores"])
            self.assertEqual([r["step"] for r in resumed["rows"]], [0, 8, 16])
            self.assertEqual(resumed["rows"][-1]["scores"], clean["rows"][-1]["scores"])
            self.assertEqual(resumed["rows"][-1]["model"], clean["rows"][-1]["model"])
            a, b = [
                torch.load(root / key / "endpoint.pt", weights_only=True, map_location="cpu")
                for key in ("full", "second")
            ]
            for field in ("net", "opt", "cpu"):
                self.assertTrue(full_match(a[field], b[field]))
            self.assertTrue(all(int(s["step"]) == 18 for s in b["opt"]["state"].values()))

    def test_mismatch(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            prepare(root / "data", updates=16)
            src = source_for(root, "sequence")
            with self.assertRaisesRegex(ValueError, "Wrong parent design"):
                run(src, root / "data", root / "wrong", "packet", "ordinary", stop=8, mini=True)
            path = root / "data/apart"
            raw = path.read_bytes()
            path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
            with self.assertRaisesRegex(ValueError, "Changed training data"):
                run(src, root / "data", root / "bad", "sequence", "apart", stop=8, mini=True)
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                data_for(root / "data", "ordinary", False)
            pub = json.loads((src / "run.json").read_text())
            pub["rows"][-1]["model"] = "a" * 64
            (src / "run.json").write_text(json.dumps(pub))
            with self.assertRaisesRegex(ValueError, "Unsealed"):
                run(src, root / "data", root / "surprise", "sequence", "ordinary", stop=8, mini=True)
