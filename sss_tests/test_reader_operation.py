from copy import deepcopy
import hashlib
from itertools import product
from pathlib import Path
import unittest

from sss.suites.ascii_school.reader_compose import Request
from sss.suites.ascii_school.reader_operation import (
    CELLS, CONDITIONS, CRITERIA, NAMES, OP, PLAN, SOURCES,
    faces, operation_mask, schedule, summarize, tests as comparisons,
)
from sss.suites.ascii_school.reader_route_exchange import donors
from sss.suites.ascii_school.reader_substeps import panels
from tools.residual.reader_operation import effects, results, validate_joint, verified, verify_panel


def sample(n):
    return {c: {p: {k: [False]*n for k in CRITERIA} for p in NAMES} for c in CELLS}


def trial(second, n):
    edits = {k: dict(both=0, flips=0) for k in ("key", "order", "alternative", "first", "second")}
    return dict(exact=0, stop=n, strict=0, first=n, second=second, joint=second, exact_joint=0,
                margin=-1.0, followed_swap=0, followed_other=0, edits=edits,
                common=dict(families=n, complete=0, total=6*n, exact=0,
                            relevant=dict(pairs=3*n, both=0, flips=0),
                            nuisance=dict(pairs=2*n, both=0, flips=0)))


def fixture(n=576):
    changes, patterns = summarize(sample(n), n)
    cells, base, pairs = {}, {}, {}
    for a, b, c in CONDITIONS:
        second = n if (b, c) == ("correct", "asked") else 0
        entry = cells["_".join((a, b, c))] = {p: trial(second, n) for p in NAMES}
        if c == "any":
            src = base[a+"_"+b] = deepcopy(entry)
            for row in src.values():
                del row["followed_other"]
    for label, table in changes.items():
        if "_any_to_" in label and label.endswith("_any"):
            pairs[label[:-4].replace("_any_to_", "_to_")] = deepcopy(table)
    report = dict(calls=n*8, native="replay", cells=cells, changes=changes, patterns=patterns,
                  seconds=dict.fromkeys(CELLS, 1.0), replay_s=2.0, operation_s=29.0)
    reference = dict(cells=base, changes=pairs, native="replay")
    return report, reference


class OperationMask(unittest.TestCase):
    def test_design(self):
        self.assertEqual(len(schedule()), 9)
        self.assertEqual(tuple(job[1:] for job in schedule()), tuple(SOURCES))
        self.assertEqual(len(set(SOURCES.values())), 9)
        self.assertEqual(len(set(comparisons())), 27)
        self.assertEqual(len(set(faces())), 9)
        plan = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/SUBSTEPS-OPERATION.md"
        self.assertEqual(hashlib.sha256(plan.read_bytes()).hexdigest(), PLAN)

    def test_all_requests(self):
        for name, pairs in panels().items():
            if name not in ("validation", "fresh"):
                continue
            requests, _ = donors(pairs)
            self.assertEqual(len(requests), 4608)
            for r in requests:
                all_, asked, other = (operation_mask(r, a) for a in OP)
                self.assertTrue(all(all_))
                self.assertEqual(sum(asked), 12)
                self.assertEqual(tuple(not v for v in asked), other)
                self.assertTrue(asked[r.trace()[1]])
                key = r.table[r.trace()[1]][0]
                for k, select in product((key, key ^ 1), (asked, other)):
                    item, = [row for ok, row in zip(select, r.table, strict=True) if ok and row[0] == k]
                    if (k == key) != (select == asked):
                        self.assertNotEqual(item[3], r.answer())

    def test_label_and_input_independence(self):
        rows = tuple((k, 12+op, None, None) for k, op in product(range(12), range(2)))
        r = Request(rows, 0, (1, 0))
        edges = Request(rows, 8, (0, 0))
        self.assertEqual(operation_mask(r, "asked"), operation_mask(edges, "asked"))
        self.assertEqual(operation_mask(r, "other"), operation_mask(Request(rows, 0, (1, 1)), "asked"))
        with self.assertRaises(ValueError):
            operation_mask(r, "correct")
        with self.assertRaises(ValueError):
            operation_mask(Request(rows[:-1], 8, (0, 0)), "any")
        with self.assertRaises(ValueError):
            operation_mask(Request(rows, 1, (0,)), "asked")


class JointTrials(unittest.TestCase):
    def test_bit_order(self):
        for key, names in faces():
            hits = sample(64)
            for i, cell in enumerate(names):
                hits[cell]["BA"]["exact"] = [bool(b & (1 << i)) for b in range(64)]
            changes, patterns = summarize(hits, 64)
            self.assertEqual(patterns[key]["BA"]["exact"], [1]*64)
            self.assertEqual(patterns[key]["BA"]["strict"][0], 64)
            self.assertEqual(len(changes), 54)
            cells = {name: {p: {k: sum(v) for k, v in flags.items()} for p, flags in block.items()}
                     for name, block in hits.items()}
            validate_joint(dict(cells=cells, changes=changes, patterns=patterns), 64)

    def test_unique(self):
        hits = sample(5)
        role = "repeat_free_asked"
        hits[role]["BA"]["exact"] = [True]*5
        hits[role]["BA"]["strict"] = [True, False, False, False, True]
        for i, name in enumerate(("self_free_asked", "shift_free_asked", "repeat_free_other"), 1):
            hits[name]["BA"]["exact"][i] = True
        hits["repeat_free_any"]["BA"]["exact"][4] = True
        _, patterns = summarize(hits, 5)
        self.assertEqual(patterns["free"]["BA"]["exact"][8], 1)
        self.assertEqual(patterns["free"]["BA"]["strict"][8], 2)

    def test_reject_invalid_vectors(self):
        for bad in ([0], [], [False, True], [[True]]):
            trial = sample(1)
            trial["repeat_free_any"]["AA"]["exact"] = bad
            with self.assertRaises(ValueError):
                summarize(trial, 1)
        bad = sample(1)
        bad["self_free_asked"]["AA"]["strict"] = [True]
        with self.assertRaises(ValueError):
            summarize(bad, 1)


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = fixture()

    def test_full_panel_and_controls(self):
        panel, source = self.fixture
        verify_panel(panel, source)
        base = dict(step=245760, seed=7612, arm="original", panels="panels", checkpoint="ckpt",
                    parent="parent", model="model")
        report = dict(**base, scores=dict(fresh=panel, validation=panel), plan=PLAN, elapsed=80, restore_s=1)
        reference = dict(**base, scores=dict(fresh=source, validation=source))
        job = schedule()[0]
        self.assertIs(verified(report, job, reference), report)
        data = results(report)
        self.assertEqual([len(x) for x in data.values()], [54, 144, 216, 864])
        self.assertTrue(all(not r["passes"] and not r["ab_loss"] for r in data["effects"]))
        for label in ("plan", "checkpoint", "panels", "parent", "seed", "model", "arm"):
            with self.assertRaises(ValueError):
                verified(dict(report, **{label: "other"}), job, reference)

    def test_shift_and_ab(self):
        cells = deepcopy(self.fixture[0]["cells"])
        cells["self_free_any"]["AB"]["exact"] = 1
        target = cells["self_free_asked"]["BA"]
        target["exact"] = 2
        def decision():
            return next(r for r in effects(cells) if r["baseline"] == "self_free_any"
                        and r["target"] == "self_free_asked")
        self.assertFalse(decision()["passes"])
        target["edits"]["order"]["both"] = 1
        self.assertTrue(decision()["passes"] and decision()["ab_loss"])
        self.assertFalse(decision()["strict_pass"])
        cells["self_free_other"]["BA"]["exact"] = 2
        self.assertFalse(decision()["passes"])

    def test_shared_replay(self):
        for key in ("stop", "margin", "followed_swap"):
            panel, source = deepcopy(self.fixture)
            source["cells"]["shift_swapped"]["BA"][key] += 1
            with self.assertRaisesRegex(ValueError, "Shared exchange"):
                verify_panel(panel, source)
        panel, source = deepcopy(self.fixture)
        source["changes"]["shift_free_to_repeat_free"]["BA"]["strict"]["kept"] = 1
        with self.assertRaisesRegex(ValueError, "Shared transition"):
            verify_panel(panel, source)

    def test_rows_and_overlap(self):
        for cell, rank in (("self_correct_asked", 0), ("self_free_other", 1),
                           ("self_swapped_asked", 1)):
            panel, source = deepcopy(self.fixture)
            panel["cells"][cell]["BA"].update(second=rank, joint=rank)
            with self.assertRaises(ValueError):
                verify_panel(panel, source)
        panel, source = deepcopy(self.fixture)
        bins = panel["patterns"]["free"]["BA"]["strict"]
        bins[0], bins[8] = 575, 1
        with self.assertRaisesRegex(ValueError, "joint margin"):
            verify_panel(panel, source)
