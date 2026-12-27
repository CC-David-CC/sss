"""Check constructed cases and replay the measured switch cohorts separately."""

from copy import deepcopy
import json
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_compose import OMIT
from sss.suites.ascii_school.reader_substeps_field_switch import PINS, STRIDE, plan
from tools.residual.reader_substeps_compare import composition
from tools.residual.reader_substeps_field_switch import ROOT, SEEDS, exposure, load, report, symbols, verify


def reseal(run):
    run["archive"]["aggregate"] = digest({k: v for k, v in run.items() if k != "archive"})
    return run


def fixture():
    # Reuse the field-only reading shapes. No measured C result is required or written.
    before, after = [[json.loads(line) for line in (ROOT/f"p4-{step}.jsonl").read_bytes().splitlines()]
                     for step in (24576, 27648)]
    records = {}
    for seed, old, run in zip(SEEDS, before, after, strict=True):
        run["design"].update(schedule="p4_compose", fork=24576, field_parent=PINS[24576][seed],
                             order=digest(plan(seed, 24576)[:27648]), composition=composition(),
                             omitted=list(OMIT), objective="both")
        run["rows"][0]["interval"] = [0.]*14
        run["archive"]["run_sha256"] = digest(run)
        records[seed] = old, reseal(run)
    return records


class SwitchReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = fixture()

    def test_three_complete_histories(self):
        runs = {seed: [verify(run, old, seed, 24576, 24576)]
                for seed, (old, run) in self.records.items()}
        sections = report(runs)
        self.assertEqual(len(sections["answers"].splitlines()), 8)
        self.assertEqual(len(sections["depth"].splitlines()), 26)
        self.assertEqual(len(sections["checks"].splitlines()), 8)
        self.assertEqual(len(sections["cost"].splitlines()), 5)
        runs.pop(7613)
        with self.assertRaises(ValueError):
            report(runs)

    def test_no_adjacent_or_crossed_history(self):
        prior, original = self.records[7612]
        for k, bad in (("fork", 49152), ("parent", PINS[24576][7614]),
                       ("field_parent", PINS[49152][7612]), ("order", prior["design"]["order"]),
                       ("start", 24576+STRIDE), ("composition", "changed"), ("omitted", [0, 1]),
                       ("objective", "route"), ("tokens", 0)):
            run = deepcopy(original)
            run["design"][k] = bad
            with self.subTest(k=k), self.assertRaises(ValueError):
                verify(reseal(run), prior, 7612, 24576, 24576)
        for fork, end in ((24576, 24576), (49152, 27648), (24576, 73729)):
            with self.assertRaises(ValueError):
                load(fork, end)

    def test_must_replay_and_reconcile_edits(self):
        prior, original = self.records[7613]
        for key in ("replay", "retention", "clock", "loss", "unsealed"):
            run = deepcopy(original)
            if key == "replay":
                run["boundary"]["fresh"]["native"]["cells"]["omitted"]["stages"][0]["margin"] += 1
            elif key == "retention":
                run["rows"][0]["scores"]["fresh"]["native"]["cells"]["omitted"]["change"]["lost"] += 1
            elif key == "clock":
                run["restore_s"] = 0
            elif key == "loss":
                run["rows"][0]["interval"].pop()
            else:
                run["save_s"] += 1
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify(run if key == "unsealed" else reseal(run), prior, 7613, 24576, 24576)

    def test_imperfect_stop_keeps_symbol_uncertainty(self):
        self.assertEqual(symbols(dict(exact=4, stop=6), 6), "4")
        self.assertEqual(symbols(dict(exact=4, stop=5), 6), "4–5")
        self.assertEqual(symbols(dict(exact=0, stop=0), 6), "0–6")
        with self.assertRaises(ValueError):
            symbols(dict(exact=4, stop=3), 6)


class MeasuredSwitch(unittest.TestCase):
    def test_first_early_fork(self):
        from sss.records import file_sha256

        self.assertEqual(file_sha256(ROOT/"switch-24576-27648.jsonl"),
                         "41255bdaeb3f7c9849245a0c3c390b292802acbb26c12593fde2dc1b89fac03c")
        runs = load(24576, 27648)
        rendered = report(runs)
        body = (ROOT/"SWITCH-24576-27648.md").read_text()
        for part in rendered.values():
            self.assertIn(part, body)
        for seed, hit, single in zip(SEEDS, (215, 1026, 1680), (96, 59, 83), strict=True):
            panel = runs[seed][0]["rows"][0]["scores"]["fresh"]
            self.assertEqual(panel["native"]["cells"]["familiar"]["stages"][-1]["exact"], hit)
            self.assertEqual(panel["fields"]["26"]["stages"][-1]["exact"], single)
            self.assertTrue(all(x["membership"]["strict"] == 0 for x in panel["fields"].values()))
            self.assertEqual(panel["selection"]["conflict"]["membership"]["strict"], 0)
            ba = panel["native"]["cells"]["omitted"]
            self.assertLess(ba["membership"]["strict"], ba["controls"]["reversed"]["strict"])

    def test_first_matched_exposure(self):
        from sss.records import file_sha256

        self.assertEqual(file_sha256(ROOT/"switch-49152-52224.jsonl"),
                         "1a342a4d186d92e9af9a2e80a7bdb96983b8d6f36079c71decadf77016271c05")
        early, late = load(24576, 27648), load(49152, 52224)
        body = (ROOT/"SWITCH-49152-52224.md").read_text()
        for part in report(late).values():
            self.assertIn(part, body)
        paired = exposure(early, late)
        self.assertIn(paired, body)
        for seed, gain in zip(SEEDS, (485, 22, -1276), strict=True):
            panel = late[seed][0]["rows"][0]["scores"]["fresh"]
            row, = [r for r in paired.splitlines() if r.startswith(f"|{seed}|familiar|")]
            self.assertEqual(int(row.split("|")[-5]), gain)
            for cell in panel["fields"].values():
                self.assertEqual(cell["block4"]["right"], 1152)
                self.assertEqual(cell["stages"][-1]["stop"], 1152)
                self.assertEqual(cell["membership"]["strict"], 0)
            self.assertEqual(panel["fields"]["30"]["stages"][-1]["exact"], 0)
            ba = panel["native"]["cells"]["omitted"]
            self.assertEqual(ba["stages"][2]["native"][1], 0)
            self.assertLess(ba["membership"]["strict"], ba["controls"]["reversed"]["strict"])
        with self.assertRaises(ValueError):
            exposure(late, early)
        with self.assertRaises(ValueError):
            exposure(early, {**late, 7614: []})
        with self.assertRaises(ValueError):
            exposure(early, {7612: late[7612]})
