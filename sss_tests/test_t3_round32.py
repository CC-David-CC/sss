import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.session_lessons import choices, choice_report, panel, report
from tools.residual.t3_continuation import retained
from tools.residual.t3_round32 import ORDER, check_retention, check_session, index_session


class ContinuationReport(unittest.TestCase):
    def test_bind_two_development_modes(self):
        run = dict(seed=5212, depth={"backward": 3}, rounds=[{"candidate": "candidate"}],
                   checkpoint="checkpoint")
        identity = dict(seed=5212, k=3, round=32, step=2048, checkpoint="checkpoint")
        plans = dict(report("candidate", {e.identity: True for e in panel()},
                            "ascii-t3-causal-argmax-through-stop"), **identity)
        check_session(plans, run, False)
        for change in (dict(round=16), dict(step=1024), dict(k=2), dict(model="other"),
                       dict(panel_id="other"), dict(unavailable=1), dict(weights_updated=True)):
            with self.assertRaises(ValueError):
                check_session(plans | change, run, False)
        with self.assertRaises(ValueError):
            check_session(plans, run, True)
        for mask in range(16):
            answers = [dict(id=r["id"], answer=r["correct"] if (mask >> (i % 4)) & 1 else "")
                       for i, r in enumerate(choices())]
            row = dict(choice_report("candidate", answers, "forced-A-or-B"), ties=0, **identity)
            check_session(row, run, True)
        with self.assertRaisesRegex(ValueError, "verdict groups"):
            check_session(row | dict(both_verdicts=0), run, True)

    def test_no_duplicate_endpoints(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plans.jsonl"
            lines = [json.dumps(dict(seed=s, k=k)) for s, k in ORDER]
            path.write_text("\n".join(reversed(lines)))
            self.assertEqual(set(index_session(path)), set(ORDER))
            for bad in (lines[:-1], lines+[lines[0]], lines[:-1]+[lines[0]]):
                path.write_text("\n".join(bad))
                with self.assertRaisesRegex(ValueError, "session run"):
                    index_session(path)

    def test_fixed_cases_across_three_observations(self):
        skills = {i: "copy" for i in range(8)}
        runs = dict(rounds=[dict(skills={"ascii.copy": {"exact": 4}}) for _ in range(32)])
        terms = retained([0, 1, 2, 3], [0, 1, 4, 5], [0, 2, 4, 6], skills)
        check_retention(runs, terms, {"copy": 8})
        terms["persistent"]["skills"]["copy"] = terms["persistent"]["total"] = 2
        with self.assertRaisesRegex(ValueError, "retained skill"):
            check_retention(runs, terms, {"copy": 8})
