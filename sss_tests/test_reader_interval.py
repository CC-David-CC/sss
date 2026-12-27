"""Synthetic accounting tests for the within-block timing report."""

from copy import deepcopy
import csv
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree.ElementTree import fromstring

from tools.residual import reader_interval as m


def fake_cell(n, correct, last):
    value = dict(now=correct)
    if last is not None:
        keep = min(last, correct)
        value.update(kept=keep, gained=correct-keep, lost=last-keep)
    return dict(n=n, first=correct, second=correct, exact=value, strict=value,
                linked=value, linked_exact=correct, shifted_strict=0,
                tables_up=int(last is not None and correct > last),
                tables_down=int(last is not None and correct < last), loss=1-correct/n)


def example():
    # Purposefully fictitious. These records exercise the renderer alone and
    # have no original model fingerprints. They cannot pass the input gate.
    example_rows, orders = [], []
    for i, step in enumerate(m.STEPS):
        row, detail = dict(step=step), dict(step=step)
        if i:
            row["train_answer"] = 0.5
        for split, tables in m.TOTALS.items():
            row[split] = {"familiar": fake_cell(tables*36, i*3, (i-1)*3 if i else None)}
            detail[split] = {}
            for code in m.PROGRAMS:
                z = fake_cell(tables*12, i, i-1 if i else None)
                detail[split][code] = dict(first=i, second=i, **{k:z["exact"] for k in m.FLAGS})
        example_rows.append(row)
        orders.append(detail)
    counts, changes, events = m.highlights(example_rows)
    return dict(counts=counts, changes=changes, events=events, orders=orders, observations=example_rows,
                replay=2., observing=1., peak=2097152)


class CheckTimingTables(unittest.TestCase):
    def test_movement_and_reversal(self):
        records = example()["counts"]
        out = m.deltas(records)
        self.assertEqual(len(out), 32)
        self.assertEqual(sum(r["net"] for r in out), 96)
        self.assertEqual(sum(r["share"] for r in out), 1.)
        move = deepcopy(records[:3])
        move[-1].update(fresh=2, lost=2, gained=1, kept=1)
        first, second = m.deltas(move)
        self.assertEqual(first["share"], 1.5)
        self.assertEqual((second["net"], second["share"]), (-1, -.5))
        move[-1].update(fresh=0, lost=3, gained=0, kept=0)
        self.assertIsNone(m.deltas(move)[0]["share"])
        move[-1]["gained"] = 1
        with self.assertRaises(ValueError):
            m.deltas(move)
        with self.assertRaises(ValueError):
            m.deltas(records[::2])

    def test_coincident_and_late_crossings(self):
        obs = example()["observations"]
        for split, correct in (("practice", 2189), ("fresh", 1556)):
            start = 0 if split == "practice" else 31
            for i in range(start, 33):
                old = None if not i else obs[i-1][split]["familiar"]["exact"]["now"]
                obs[i][split]["familiar"] = fake_cell(2304 if not start else 1728, correct, old)
        summary = m.highlights(obs)[2]
        self.assertEqual(m.crossing(summary["practice"]), "≤61,440")
        self.assertEqual(summary["fresh"], m.STEPS[-2])
        self.assertEqual(summary["through_end"], summary["joint"])
        self.assertEqual(summary["largest_gain_ends"], [m.STEPS[-2]])

    def test_location_partition(self):
        obs = example()["observations"]
        obs[-1]["fresh"]["familiar"].update(linked=dict(now=100), linked_exact=90)
        r = m.paired(obs)[-1]
        self.assertEqual((r["joint"], r["answer_only"], r["rows_only"], r["neither"]),
                         (90, 6, 10, 1622))

    def test_answer_change_during_loss_increase(self):
        table = {s: example() for s in m.PINS}
        rows = table[7612]["counts"]
        for i, value in enumerate((0, 9, 9, 8)):
            rows[i]["fresh_symbol_loss"] = 2+i
            rows[i]["fresh"] = value
        note = m.narrative(table)
        self.assertIn("| 7612 | fresh | 3/32 | 1 | 1 | 1 |", note)
        self.assertIn("| 7612 | practice | 0/32 | 0 | 0 | 0 |", note)

    def test_complete_tables(self):
        table = {s: example() for s in m.PINS}
        bundle = m.files(table)
        self.assertEqual(bundle, m.files(table))
        self.assertEqual(len(bundle), 8)
        for key, rows in (("answers", 99), ("changes", 96), ("instructions", 792)):
            data = list(csv.DictReader(StringIO(bundle[key+".csv"])))
            self.assertEqual(len(data), rows)
            self.assertEqual(set(int(r["seed"]) for r in data), set(m.PINS))
        self.assertEqual(data[0]["exact_kept"], "")
        self.assertEqual(data[-1]["exact_kept"], "31")
        self.assertEqual(data[-1]["program"], "BA")
        self.assertIn("| 7614 |", bundle["README.md"])
        for name in ("learning", "orders", "rows", "loss"):
            svg = bundle[name+".svg"]
            self.assertEqual(fromstring(svg).attrib["role"], "img")
            self.assertIn("61,440", svg)
            self.assertIn("73,728", svg)
            self.assertNotIn("nan", svg.lower())

    def test_requires_verified_history(self):
        with TemporaryDirectory() as d:
            base = Path(d)
            with self.assertRaises(ValueError):
                m.view(base)
            (base/"timing-7612.json").write_text('{"seed":7612}', encoding="utf-8")
            with self.assertRaises(ValueError):
                m.view(base)

    def test_link_bound_by_enumeration(self):
        from itertools import product
        # Each state encodes both locations (2) and the stopped answer (1).
        transitions = list(product(range(4), repeat=2))
        for group in product(transitions, repeat=3):
            def counts(bit):
                kept = sum((a & bit) == (b & bit) == bit for a, b in group)
                gained = sum((a & bit) != bit and (b & bit) == bit for a, b in group)
                return dict(kept=kept, gained=gained)
            cell = dict(exact=counts(1), linked=counts(2), joint=counts(3))
            expected = group.count((2, 3))
            lo, hi = m.persistent_links(cell)
            self.assertLessEqual(0, lo)
            self.assertLessEqual(lo, expected)
            self.assertLessEqual(expected, hi)
            self.assertLessEqual(hi, cell["exact"]["gained"])
        with self.assertRaises(ValueError):
            m.persistent_links(dict(exact=dict(gained=0), linked=dict(gained=0, kept=1),
                                    joint=dict(gained=1, kept=0)))
