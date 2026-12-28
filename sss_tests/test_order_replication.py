"""Three-seed comparison checks using only constructed E3 policy records."""

import unittest
from xml.etree import ElementTree as ET

from sss.suites.ascii_school.learned.curriculum import COMMON, SEEDS
from sss_tests.test_learned_order_matrix import fixture
from tools.residual.learned.order_matrix import ARMS, PANELS
from tools.residual.learned.order_replication import chart, direction, replicated, table


def histories():
    inputs, settings, parents = [], dict(source_digest="d"*64, seeds={}), []
    for i, seed in enumerate(SEEDS):
        pin = str(i+1)*64
        s, a, setup, base = fixture()
        settings["seeds"][str(seed)] = setup["seeds"]["7612"]
        parent = dict(base[0], seed=seed, checkpoint=chr(97+i)*64)
        parents.append(parent)
        s["paired"][str(seed)] = s["paired"].pop("7612")
        for arm in ARMS:
            src, key = "7612-"+arm, f"{seed}-{arm}"
            s["runs"][key] = dict(s["runs"].pop(src), bank=pin, seed=seed,
                                   parent=parent["checkpoint"])
            a["runs"][key] = a["runs"].pop(src)
        inputs.append((s, a, pin))
    return inputs, settings, parents


class Replication(unittest.TestCase):
    def test_three_frozen_censuses_and_chart(self):
        inputs, settings, parents = histories()
        panels, rows = replicated(inputs[::-1], settings, parents)
        md = table(panels, rows)
        self.assertEqual(md.count("All five | +60 | +60 | +60 | +8.33"), 2)
        self.assertEqual(md.count("96 / 80 / 50"), 30)
        self.assertEqual(md.count("96 / 80 / 62"), 30)
        xml = ET.fromstring(chart(panels))
        texts = [t.text for t in xml.findall("{*}text")]
        self.assertEqual((texts.count("50"), texts.count("62")), (30, 30))
        self.assertEqual(set(COMMON), {x for x in texts if x in COMMON})
        self.assertTrue(xml.find("{*}desc").text)
        for item in xml.findall("{*}rect"):
            x, y, w, h = (float(item.get(k)) for k in ("x", "y", "width", "height"))
            self.assertTrue(0 <= x <= x+w <= 1192 and 0 <= y <= y+h <= 968)

    def test_distinct_seeds(self):
        rows, cfg, p = histories()
        with self.assertRaisesRegex(ValueError, "All three"):
            replicated(rows[:-1], cfg, p)
        with self.assertRaisesRegex(ValueError, "Duplicate seed"):
            replicated(rows[:2]+rows[:1], cfg, p)

    def test_mismatched_census(self):
        rows, cfg, p = histories()
        rows[0] = (*rows[0][:2], rows[-1][2])
        with self.assertRaisesRegex(ValueError, "Different reader census"):
            replicated(rows, cfg, p)

    def test_changed_panel(self):
        rows, cfg, p = histories()
        for r in rows[0][0]["runs"].values():
            for reading in r["fingerprints"].values():
                reading[PANELS[0]]["ids"] = "new"
        with self.assertRaisesRegex(ValueError, "Changed development"):
            replicated(rows, cfg, p)

    def test_equal_totals_can_hide_mismatched_turnover(self):
        rows, cfg, p = histories()
        pair = rows[0][0]["paired"]["7612"]["fresh"]["matched"]["common"]
        pair["retained"] -= 1
        pair["neither"] -= 1
        pair["gained"] += 1
        pair["lost"] += 1
        with self.assertRaisesRegex(ValueError, "Turnover"):
            replicated(rows, cfg, p)

    def test_no_winner_with_mixed_signs(self):
        self.assertIn("unresolved", direction([1, -5, 30]))
        self.assertIn("tie", direction([1, 0, 2]))
        self.assertIn("Tied", direction([0, 0, 0]))
        self.assertIn("Concentrated", direction([-2, -1, -1]))
