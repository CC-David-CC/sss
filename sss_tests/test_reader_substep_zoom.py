"""Audit synthetic trajectories with known gains, losses and boundary crossings."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.residual import reader_substeps_zoom as z


def sample(n, exact):
    # Synthetic, all stops correct. Use the exact mask for the strict and linked controls.
    return dict(n=n, symbol=exact, stop=n, loss=2., first=n, second=exact,
                linked_exact=exact, shifted_strict=0, **{k: dict(now=exact) for k in z.TRACKED})


def interval(now, gains, losses):
    row = sample(576, now)
    row.update(tables_up=int(bool(gains)), tables_down=int(bool(losses)))
    for k in z.TRACKED:
        row[k].update(gained=gains, lost=losses, kept=now-gains)
    return row


def curve(points):
    def panel(x):
        return {"familiar": dict(exact=dict(now=x))}
    return [dict(step=s, practice=panel(p), fresh=panel(f)) for s, (p, f) in zip(z.STEPS, points, strict=True)]


class Timing(unittest.TestCase):
    def test_pins(self):
        for seed in z.PINS:
            a, b = z.reference(seed)
            self.assertEqual(b["design"]["parent"], a["sha256"])
            self.assertEqual(b["design"]["steps"], [64512, 67584, 70656, 73728])
            for point in (a["rows"][-1], b["rows"][-1]):
                for split, tables in z.TOTALS.items():
                    for family, width in (("familiar", 36), ("omitted", 12)):
                        ref = point["scores"][split]["native"]["cells"][family]
                        self.assertEqual(ref["membership"]["n"], tables*width)
        with self.assertRaises(ValueError):
            z.reference(7615)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for step in (61440, 73728):
                (root/f"compare-7612-packet-staged-{step}.json").write_text("{}")
            with self.assertRaises(ValueError):
                z.reference(7612, root)

    def test_tied_totals_hide_churn(self):
        before = sample(576, 4)
        z.cell(before, None, 48, 12, None)
        current = interval(4, 2, 2)
        z.cell(current, before, 48, 12, None)
        for trail, bad in (("tables_up", 3), ("first", 0), ("stop", 3), ("n", 1728),
                           ("exact.kept", 4), ("strict.lost", 3), ("linked.gained", -1),
                           ("loss", float("nan")), ("shifted_strict", True), ("linked_exact", 5)):
            row = deepcopy(current)
            obj = row
            for k in trail.split(".")[:-1]:
                obj = obj[k]
            obj[trail.split(".")[-1]] = bad
            with self.subTest(trail=trail), self.assertRaises(ValueError):
                z.cell(row, before, 48, 12, None)
        with self.assertRaises(ValueError):
            z.cell(dict(current, ids=[1, 3]), before, 48, 12, None)

    def test_distinct_crossings_and_relapse(self):
        low, high = (2188, 1555), (2189, 1556)
        t = z.summarize(curve([low, (2189, 1555), high, low, high]+[high]*28))
        self.assertEqual((t["practice"], t["fresh"], t["joint"]), (61824, 62208, 62208))
        self.assertEqual((t["through_end"], t["exits"]), (62976, 1))
        self.assertEqual(t["largest_gain_ends"], [62208, 62976])
        a = z.summarize(curve([high]*33))
        self.assertEqual(a["practice"], z.STEPS[0])
        b = z.summarize(curve([low]*32+[high]))
        self.assertEqual(b["joint"], 73728)
        self.assertIsNone(b["through_end"])
        self.assertIsNone(z.summarize(curve([low]*33))["joint"])
        with self.assertRaises(ValueError):
            z.summarize(curve([low]*33)[1:])

    def test_input_fields(self):
        with TemporaryDirectory() as d:
            p = Path(d)/"sample.json"
            for text in ('{"foo":0}', '{"seed":7612,"seed":7614}'):
                p.write_text(text)
                with self.assertRaises(ValueError):
                    z.read(p)
        for report in (dict(mini=True), dict(seed=7612, readings=[{}])):
            with self.assertRaises(ValueError):
                z.verify(report)

    def test_full_checker_with_artificial_interiors(self):
        # Exercise every digest and interval gate. All unsaved points are
        # arbitrary test fixtures, never published or used as measurements.
        a, b = z.reference(7614)
        saved = {r["step"]: r for r in [a["rows"][-1], *b["rows"]]}
        items = []
        for i, s in enumerate(z.STEPS):
            row = dict(step=s, model=saved[s]["model"] if s in saved else f"{i:064x}", observation_s=1.)
            if i:
                row["train_answer"] = b["rows"][(i-1)//8]["interval"]["C"]["mean"][0]
            for split, tables in z.TOTALS.items():
                row[split] = {}
                for label, width in (("familiar", 36), ("omitted", 12)):
                    val = sample(width*tables, 0)
                    if s in (61440, 73728):
                        source = saved[s]["scores"][split]["native"]["cells"][label]
                        raw = source["stages"][-1]
                        trace = source["dependency"]["native"]
                        first = width*tables-trace["first_miss"]["n"]
                        n = trace["both"]["n"]
                        val.update(symbol=raw["exact"], stop=raw["stop"], loss=raw["loss"],
                                   first=first, second=n, linked_exact=trace["both"]["exact"],
                                   shifted_strict=source["controls"]["shifted"]["strict"],
                                   exact=dict(now=raw["exact"]), strict=dict(now=raw["strict"]),
                                   linked=dict(now=n))
                    if i:
                        last = items[-1][split][label]
                        for name in z.TRACKED:
                            left, right = last[name]["now"], val[name]["now"]
                            val[name].update(kept=0, gained=right, lost=left)
                        val.update(tables_up=(val["exact"]["now"]+width-1)//width,
                                   tables_down=(last["exact"]["now"]+width-1)//width)
                    row[split][label] = val
            items.append(row)
        test = dict(seed=7614, schema=1, stride=384, mini=False, checked=list(z.STEPS[8::8]),
                    replay_s=70., peak_B=1, parent=a["sha256"], original=b["sha256"], readings=items)
        self.assertIs(z.verify(test), test)
        for i, k, value in ((8, "model", "d"*64), (2, "step", 61440), (3, "train_answer", 99.),
                            (32, "observation_s", 100.), (10, "raw_outputs", [])):
            altered = deepcopy(test)
            altered["readings"][i][k] = value
            with self.subTest(key=k), self.assertRaises(ValueError):
                z.verify(altered)


class InstructionCounts(unittest.TestCase):
    def test_crossing_edits_are_separate(self):
        n = 576
        def item(code):
            row = {k: dict(now=n) for k in z.FLAGS}
            row.update(first=n, second=n)
            if code == "BA":
                row["exact"]["now"] = row["same"]["now"] = row["joint"]["now"] = 0
            if code != "AB":
                row["strict"]["now"] = 0
            return row
        data = {k: item(k) for k in z.PROGRAMS}
        panel = {"familiar": sample(n*3, n*3), "omitted": sample(n, 0)}
        panel["familiar"]["strict"]["now"] = n
        panel["omitted"].update(first=n, second=n, linked=dict(now=n))
        z.check_split(data, None, panel, n)
        for code, field, bad in (("BA", "same", 1), ("AA", "strict", 1),
                                 ("AB", "same", 0), ("AB", "joint", False)):
            edited = deepcopy(data)
            edited[code][field]["now"] = bad
            with self.subTest(code=code, field=field), self.assertRaises(ValueError):
                z.check_split(edited, None, panel, n)
        data["AA"]["per_request"] = []
        with self.assertRaises(ValueError):
            z.check_split(data, None, panel, n)

    def test_subsets_cannot_rotate_beyond_union(self):
        formerly = dict(first=12, second=12, **{k: dict(now=12) for k in z.FLAGS})
        now = dict(first=12, second=12, **{
            k: dict(now=12, kept=12, lost=0, gained=0) for k in z.FLAGS})
        z.check_instruction(now, formerly, 12)
        formerly["strict"]["now"] = 10
        now["strict"].update(now=10, kept=8, lost=2, gained=2)
        z.check_instruction(now, formerly, 12)
        formerly["same"]["now"] = 10
        now["same"].update(now=10, kept=10, lost=0, gained=0)
        with self.assertRaises(ValueError):
            z.check_instruction(now, formerly, 12)

    def test_order_file_is_bound_to_one_clock(self):
        from unittest.mock import patch
        from sss.records import digest

        main, supplement = [], []
        for i, step in enumerate(z.STEPS):
            row, extra = dict(step=step), dict(step=step)
            for split, tables in z.TOTALS.items():
                def transition(n):
                    return dict(now=n, kept=n, lost=0, gained=0) if i else dict(now=n)

                def full(n):
                    return dict(first=n, second=n, linked_exact=n, **{k: transition(n) for k in z.TRACKED})

                n = tables*12
                row[split] = dict(familiar=full(3*n), omitted=full(n))
                extra[split] = {k: dict(first=n, second=n, **{f: transition(n) for f in z.FLAGS})
                                for k in z.PROGRAMS}
            main.append(row)
            supplement.append(extra)
        base = dict(seed=7613, readings=main)
        report = dict(schema=1, seed=7613, timing=digest(base), orders=supplement)
        # This fixture supplies just the fields used after the complete timing verification.
        with patch.object(z, "verify", return_value=base) as verify:
            self.assertIs(z.verify_orders(base, report), supplement)
            verify.assert_called_once_with(base, z.ROOT)
            for key, value in (("schema", True), ("seed", 7612), ("timing", "0"*64),
                               ("orders", supplement[:-1]), ("orders", supplement[::-1])):
                with self.subTest(key=key), self.assertRaises(ValueError):
                    z.verify_orders(base, {**report, key: value})
            supplement[15]["practice"]["AA"]["same"]["now"] = 575
            with self.assertRaises(ValueError):
                z.verify_orders(base, report)
