"""Small artificial membership histories for the locked order comparison."""

from copy import deepcopy
import unittest
from unittest.mock import patch

from tools.residual import reader_substeps_schedule_pairs as pairs
from tools.residual.reader_substeps import SIZES


def block(seed, schedule, step):
    # Only staged has two hits at the last two readings. The first was
    # already correct. Group 1 becomes correct for the first time at 36,864.
    cfg = dict(seed=seed, arch="packet", schedule=schedule, initial=seed, parameters=1,
               torch="fixture", device="cpu", panels=1, practice=1, recompute=[], mini=True,
               tokens=1, start=step-12288, steps=[step], parent=step-12288, boundary=step-12288)
    scores = {}
    for panel, size in SIZES.items():
        cells = {}
        for family, n in (("familiar", size*3//2), ("omitted", size//2)):
            hits = int(family == "familiar")*(1+int(schedule == "staged" and step >= 36864))
            cells[family] = dict(groups=[int(i < hits) for i in range(n)], stages=[dict(exact=hits)])
        scores[panel] = dict(native=dict(cells=cells))
    return dict(design=cfg, sha256=step, elapsed=2, rows=[dict(step=step, model=step, scores=scores)])


def fixture():
    sources, blocks, runs = {}, {}, {"staged": {}, "interleaved": {}}
    for seed in pairs.SEEDS:
        paths = sources[str(seed)] = {}
        for name in runs:
            arm = runs[name][seed] = []
            paths[name] = []
            for step in range(12288, 49153, 12288):
                path = f"{seed}-{name}-{step}"
                arm.append(block(seed, name, step))
                if step > 12288:
                    paths[name].append(path)
                    blocks[path] = deepcopy(arm[-1])
            pairs.endpoint_digests(arm)
    with patch.object(pairs, "read", side_effect=lambda p: blocks[str(p)]):
        data = pairs.reduce_pair("packet", "interleaved", sources)
    return runs, data


class SchedulePairs(unittest.TestCase):
    def test_same_composition_interval_and_same_save_interval_are_different(self):
        arm = [block(7612, "interleaved", i*12288) for i in range(1, 5)]
        for panel, n in (("practice", 2304), ("fresh", 1728)):
            arm[2]["rows"][0]["scores"][panel]["native"]["cells"]["familiar"]["stages"][0]["exact"] = n
        self.assertEqual(pairs.point_pair(arm, "interleaved"), (24576, 1, 1, 1, 1, True, False))
        self.assertEqual(pairs.point_pair(arm, "direct"), (36864, 2304, 1728, 1, 1, False, False))
        with self.assertRaisesRegex(ValueError, "Missing acquisition"):
            pairs.point_pair(arm[2:], "interleaved")

    @patch.object(pairs, "compare", return_value={})
    def test_fresh_counts_signed_ranges_and_rate(self, compare):
        runs, data = fixture()
        result = pairs.report("packet", "interleaved", runs["staged"], runs["interleaved"], data)
        compare.assert_called_once_with(runs["staged"], runs["interleaved"], "packet", "interleaved", 49152, "total")
        self.assertIn("|7612|fresh|familiar|1|1|0|1726|1|0|1|47|0|", result["overlap"])
        self.assertIn("|fresh|familiar|1|1|1|1|1|staged|", result["ranges"])
        self.assertIn("|fresh|omitted|0|0|0|0|0|unresolved|", result["ranges"])
        self.assertIn("|7612|staged|familiar|2|1|8.00|0.250000|0.125000|", result["rates"])
        self.assertNotIn("groups", str(data))

    @patch.object(pairs, "compare", return_value={})
    def test_fail_closed_on_crossed_inputs(self, compare):
        runs, data = fixture()
        for mistake in ("control", "pins", "digest", "seed"):
            bad = deepcopy(data)
            if mistake == "control":
                bad["control"] = "direct"
            elif mistake == "pins":
                bad["seeds"]["7614"]["pins"][0].reverse()
            elif mistake == "digest":
                bad["seeds"]["7612"]["endpoints"][1][1] = "changed"
            else:
                del bad["seeds"]["7613"]
            with self.subTest(mistake=mistake), self.assertRaises(ValueError):
                pairs.report("packet", "interleaved", runs["staged"], runs["interleaved"], bad)
