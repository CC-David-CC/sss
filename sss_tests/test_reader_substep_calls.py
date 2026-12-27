"""Exercise the two-call and native gates on different retained groups."""

import unittest

from tools.residual.reader_substeps_calls import interval, report
from tools.residual.reader_substeps_trajectories import SEEDS


def fixture(schedule, kept):
    def panel(n):
        free = dict(membership=dict(n=576, strict=530), valid=573, first=545, exact=543, both=540,
                    strict=531, change=dict(retained=n, lost=530-n, gained=530-n))
        modes = dict(free=dict(omitted=free),
                     shift=dict(omitted=dict(valid=573, first=545, exact=7)),
                     original=dict(omitted=dict(valid=573, first=545, exact=30)))
        native = dict(membership=dict(n=576, strict=10), change=dict(retained=2, lost=8, gained=8))
        return dict(reuse={"26": modes, "30": modes}, native=dict(cells=dict(omitted=native)))

    def block(seed, step):
        design = dict(seed=seed, arch="packet", schedule=schedule, initial="shared",
                      parameters=30451712, torch="single", device="cuda", panels="same",
                      practice="same", recompute=True, mini=False, tokens=9830400,
                      start=step-12288, steps=[step])
        return dict(design=design, rows=[dict(step=step, scores=dict(validation=panel(kept),
                                                                    fresh=panel(519)))])
    return {s: [block(s, step) for step in (36864, 49152)] for s in SEEDS}


class Calls(unittest.TestCase):
    def test_requires_both_panels_and_both_calls(self):
        staged, mixed = fixture("staged", 518), fixture("interleaved", 519)
        text = report("packet", "interleaved", staged, mixed)
        self.assertEqual(len(text.splitlines()), 14)
        self.assertIn("|7612|staged|26|518|530|530|519|11|11|2|545|540|3|7|30|False|False|", text)
        self.assertIn("|7614|interleaved|30|519|530|530|519|11|11|2|545|540|3|7|30|True|False|", text)
        mixed[7612][-1]["design"]["initial"] = "unmatched"
        with self.assertRaisesRegex(ValueError, "Different starts"):
            report("packet", "interleaved", staged, mixed)

    def test_rejects_different_inputs_and_impossible_intersections(self):
        before, after = [b["rows"][0]["scores"]["fresh"] for b in fixture("staged", 519)[7612]]
        reuse = after["reuse"]["30"]
        reuse["shift"]["omitted"]["first"] += 1
        with self.assertRaisesRegex(ValueError, "first call"):
            interval(before, after, "30")
        reuse["free"]["omitted"]["change"]["lost"] += 1
        with self.assertRaisesRegex(ValueError, "intersection"):
            interval(before, after, "30")

    def test_both_architectures_against_original_direct_controls(self):
        from tools.residual.reader_substeps_trajectories import ROOT, cohort

        body = (ROOT/"CALLS-49152.md").read_text()
        for arch in ("packet", "sequence"):
            result = report(arch, "direct", cohort(arch, "staged"), cohort(arch, "direct"))
            self.assertIn(result, body)
            for line in result.splitlines()[2:]:
                self.assertTrue(line.endswith("|False|False|"))
                self.assertEqual(line.split("|")[4:11], ["0"]*7)
        self.assertIn("|7612|staged|26|0|0|0|0|0|0|0|56|14|44|44|15|", body)

    def test_interleaved_call_paths(self):
        from tools.residual.reader_substeps_trajectories import ROOT, cohort

        index = (ROOT/"CALLS-49152.md").read_text()
        passing = []
        for arch in ("packet", "sequence"):
            name = f"INTERLEAVED-{arch.upper()}-49152.md"
            self.assertIn(f"]({name})", index)
            rows = report(arch, "interleaved", cohort(arch, "staged"), cohort(arch, "interleaved"))
            self.assertIn(rows, (ROOT/name).read_text())
            for row in rows.splitlines()[2:]:
                cells = row.strip("|").split("|")
                if cells[1] != "interleaved":
                    continue
                self.assertEqual((cells[9], cells[-1]), ("0", "False"))
                if cells[-2] == "True":
                    passing.append((arch, *cells[:4], cells[6]))
        self.assertEqual(passing, [("packet", "7612", "interleaved", "26", "546", "536")])
