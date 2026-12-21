import copy
import unittest
from sss.records import file_sha256
from sss.suites.ascii_school.residual_report import read
from sss.suites.ascii_school.pointer_report import ARMS, SPLITS
from tools.residual.signed_receipt import PRIOR, REFERENCE, paired
from tools.residual.value_chart import render


class SignedReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read(REFERENCE.with_name("signed-scores.json"))
        cls.studies = {
            4201: read(REFERENCE),
            **{int(k): v for k, v in cls.data["replicas"].items()},
        }

    def test_frozen_publication(self):
        self.assertEqual(self.data["original"], PRIOR)
        self.assertEqual(file_sha256(REFERENCE), PRIOR)
        paired(self.studies)
        self.assertEqual(
            render(self.data), (REFERENCE.parents[1] / "extra-pass.svg").read_text()
        )

    def test_seed_mismatch(self):
        for kind in ("selection", "initial", "checkpoint", "short"):
            labs = copy.deepcopy(self.studies)
            lab = labs[4202]
            if kind == "selection":
                lab["arms"]["base"]["rows"][-1]["train"]["selection"] = "7" * 64
            if kind == "initial":
                lab["arms"]["inner3"]["config"]["initial"] = "3" * 64
            if kind == "checkpoint":
                lab["audits"][-1]["arms"]["base"]["checkpoint"] = labs[4201]["audits"][
                    -1
                ]["arms"]["base"]["checkpoint"]
            if kind == "short":
                lab["arms"]["inner3"]["rows"].pop()
            with self.assertRaises(ValueError):
                paired(labs)

    def test_signed_coverage(self):
        count = 0
        for seed, replays in self.data["reports"].items():
            lab = self.studies[int(seed)]
            for report, history in zip(replays, lab["audits"], strict=True):
                self.assertEqual(report["manifest"], history["manifest"])
                for arm in ARMS:
                    count += 1
                    leaf = report["arms"][arm]
                    self.assertEqual(
                        leaf["checkpoint"], history["arms"][arm]["checkpoint"]
                    )
                    for split in SPLITS:
                        old = lab["arms"][arm]["rows"][report["round"] - 1][split]
                        scores = leaf[split]
                        p = scores["policies"]
                        for k, v in old.items():
                            s = p[{"one": "1", "max": "3", "adaptive": "adaptive"}[k]]
                            self.assertEqual(
                                (s["correct"], s["net"]), (v["exact"], v["net_points"])
                            )
                            self.assertAlmostEqual(
                                s["normalized"], 200 * s["accuracy"] - 100
                            )
                        if arm == "base":
                            self.assertNotIn("judgment", p["1"])
                            continue
                        self.assertEqual(p["adaptive"]["different_from_forced"], 0)
                        self.assertEqual(
                            p["adaptive"]["budget"]["passes"], old["adaptive"]["passes"]
                        )
                        for i, m in enumerate(scores["moves"], 1):
                            self.assertEqual(
                                m["all"]["net"],
                                p[str(i + 1)]["correct"] - p[str(i)]["correct"],
                            )
                            self.assertEqual(
                                sum(b["net"] for b in m["by_depth"]), m["all"]["net"]
                            )
                            self.assertEqual(m["interval"]["clusters"], 36)
                            if i <= 3:
                                for field in ("gained", "lost", "n"):
                                    self.assertEqual(
                                        sum(
                                            (m[k] or {}).get(field, 0)
                                            for k in (
                                                "prior_exit",
                                                "continue",
                                                "stopped",
                                            )
                                        ),
                                        m["all"][field],
                                    )
        self.assertEqual(count, 15)

    def test_replay_excludes_observations(self):
        def visit(node):
            if isinstance(node, dict):
                self.assertFalse(
                    set(node)
                    & {
                        "uid",
                        "key",
                        "table",
                        "observations",
                        "passed",
                        "expected",
                        "output",
                        "oracle",
                        "logp",
                        "prompt",
                    }
                )
                for v in node.values():
                    visit(v)
            elif isinstance(node, list):
                for v in node:
                    visit(v)

        visit(self.data)
