"""Small artificial E2 receipts, with the frozen reference and no model imports."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.records import digest
from sss.suites.ascii_school.learned.ledger import put
from tools.residual.learned.slot_live_report import (
    CODE, METRICS, MODES, ORDERS, PANELS, PLAN, SEEDS, STEPS, STUDY, assemble, binding,
    compare, extract, reading, sources, turnover,
)


def sample(root, ref, seed, panel):
    plan = ref["slot-pairs.json"]
    reader, = [r for r in ref["E2-READERS/controls.json"]["readers"] if r["seed"] == seed]
    cfg = dict(plan=PLAN, study=STUDY, training=plan["code"]["treatment"],
               history=plan["seeds"][str(seed)]["treatment"], reader=reader["model"], panel=panel,
               receipts=[digest([seed, s]) for s in STEPS], tape=digest([seed, panel]),
               models={s: digest([s, seed]) for s in STEPS})
    identity = binding(ref, seed, cfg)
    folder = root/digest(identity)
    folder.mkdir()
    results, retention = {}, {}
    for mode in MODES:
        n = 550 if mode == "unchanged" else 0
        counts = dict.fromkeys(METRICS, n)
        parts = dict(kept=n, lost=0, gained=0, neither=576-n)
        retention[mode] = {o: {m: dict(parts) for m in METRICS} for o in ORDERS}
        scores = {o: dict(counts, groups=576, calls=6912) for o in ORDERS}
        scores["all"] = dict(calls=27648)
        cost = dict(calls=27648, execution_s=1., elapsed_s=2.)
        results[mode] = {
            s: dict(model=cfg["models"][s], shifted=mode == "shift", scores=deepcopy(scores),
                    online=dict(cost, method="online"), cached=dict(cost, method="offline_join"),
                    ids=digest(panel), groups=digest(counts), decisions=digest([mode, s]), attention={})
            for s in STEPS}
    data = dict(source=CODE, config=cfg, reader=reader["model"], results=results, retention=retention,
                calls=115200, lookups=110592, setup_s=2., evaluation_s=18.,
                census=dict(pin=cfg["tape"], calls=4608, elapsed_s=1.))
    pin = put(folder/"private.json", data)
    seal = dict(run_id=folder.name, identity=identity, code=CODE, status="COMPLETE", step=49152,
                save=identity["parent"], summary=dict(file="private.json", sha256=pin))
    put(folder/"complete.json", seal)
    return folder, data


class SlotLive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = sources()

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder, self.data = sample(self.root, self.ref, 7612, "validation")
        self.item = extract(self.folder, self.ref)

    def grid(self):
        return [self.item]+[extract(sample(self.root, self.ref, s, p)[0], self.ref)
                            for s in SEEDS for p in PANELS if (s, p) != (7612, "validation")]

    def test_grid(self):
        grid = self.grid()
        report = assemble(grid[::-1], self.ref)
        self.assertEqual(report["calls"], 6*115200)
        self.assertTrue(report["threshold_pass"])
        row = report["grid"]["7612/validation"]["comparison"]
        self.assertEqual(row["BA"]["difference"], 550)
        self.assertEqual(row["BA"]["supplied_single"], 572)
        self.assertEqual(row["BA"]["shifted"], 0)
        self.assertEqual(row["familiar"]["taught"], 1650)
        self.assertNotIn(str(self.root), str(report))

    def test_missing_or_duplicate(self):
        grid = self.grid()
        for invalid in (grid[:-1], grid[:-1]+[grid[0]], grid+[grid[-1]]):
            with self.assertRaises(ValueError):
                assemble(invalid, self.ref)

    def test_replaced_policy_across_panels(self):
        grid = self.grid()
        replay = grid[1]
        replay["config"]["models"]["9216"] = digest("different")
        replay["run"] = digest(binding(self.ref, 7612, replay["config"]))
        with self.assertRaises(ValueError):
            assemble(grid, self.ref)

    def test_tampered_file(self):
        with (self.folder/"private.json").open("ab") as out:
            out.write(b" ")
        with self.assertRaises(ValueError):
            extract(self.folder, self.ref)

    def test_retained_not_endpoint(self):
        rows = self.data["results"]["unchanged"]
        old, new = [rows[t]["scores"] for t in STEPS]
        moves = self.item["retention"]["unchanged"]
        ba = moves["BA"]["strict"]
        ba.update(kept=524, lost=26, gained=26, neither=0)
        turnover(old, new, moves)
        self.assertEqual(compare(self.item, self.ref)["BA"]["taught"], 524)
        for bad in (dict(lost=25, neither=1), dict(gained=27, neither=-1), dict(kept=524.)):
            invalid = deepcopy(moves)
            invalid["BA"]["strict"].update(bad)
            with self.assertRaises(ValueError):
                turnover(old, new, invalid)

    def test_false_shift_bad_model_or_cost(self):
        row = self.data["results"]["unchanged"]["9216"]
        for change in (dict(shifted=True), dict(model=digest("other")),
                       dict(online=row["cached"]), dict(cached=dict(row["cached"], calls=27647)),
                       dict(online=dict(row["online"], elapsed_s=float("nan")))):
            with self.assertRaises(ValueError):
                reading(dict(row, **change), "unchanged", row["model"])

    def test_family_threshold_separate(self):
        for order in ("AA", "AB", "BB"):
            self.item["retention"]["unchanged"][order]["strict"].update(kept=518, neither=58)
            for step in STEPS:
                self.item["results"]["unchanged"][step]["scores"][order]["strict"] = 518
        rows = compare(self.item, self.ref)
        self.assertFalse(rows["familiar"]["passes"])
        self.assertTrue(rows["BA"]["passes"])

    def test_wrong_treatment_reference(self):
        for field, value in (("history", digest("wrong")), ("reader", digest("changed")),
                             ("receipts", [digest("one")]*2), ("panel", "practice")):
            with self.assertRaises(ValueError):
                binding(self.ref, 7612, dict(self.item["config"], **{field: value}))
