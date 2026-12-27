from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.residual.reader_ba_boundary import compare, membership


class Boundary(unittest.TestCase):
    @staticmethod
    def reading(step):
        scores = {}
        for split, n in (("practice", 768), ("validation", 576)):
            scores[split] = dict(cells={g: dict(groups=[1]+[0]*(m-1), stages=[dict(strict=1)])
                                       for g, m in (("familiar", n*3), ("omitted", n))})
        return dict(step=step, scores=scores)

    def test_equal_counts_distinct_transitions(self):
        before, after = self.reading(24576), self.reading(27648)
        mask = after["scores"]["practice"]["cells"]["familiar"]["groups"]
        mask[:2] = [0, 1]
        changes = compare(before, after, 24576)
        self.assertEqual(changes["practice"]["familiar"], dict(retained=0, lost=1, gained=1))
        self.assertEqual(changes["practice"]["omitted"], dict(retained=1, lost=0, gained=0))
        self.assertNotIn("groups", json.dumps(changes))
        with self.assertRaisesRegex(ValueError, "Nonadjacent"):
            compare(before, dict(after, step=30720), 24576)
        for bad in ([0, 0], [True, 0], [2, -1]):
            mask[:2] = bad
            with self.assertRaisesRegex(ValueError, "membership"):
                compare(before, after, 24576)

    def test_summary_preserving_change_fails_log_check(self):
        run = dict(design=dict(seed=7613, cell="packet_trace"))
        with TemporaryDirectory() as tmp, patch("tools.residual.reader_ba_boundary.sealed", return_value=run):
            base = Path(tmp)
            path = base/"7613"/"packet_trace"/"run.json"
            path.parent.mkdir(parents=True)
            data = b'{"rows":[{"groups":[1,0]}]}'
            path.write_bytes(data)
            (base/"7613-packet_trace.log").write_text(f"{sha256(data).hexdigest()}  {path}\n")
            self.assertEqual(membership(base, run, -1), {"groups": [1, 0]})
            path.write_bytes(data.replace(b"1,0", b"0,1"))
            with self.assertRaisesRegex(ValueError, "private record"):
                membership(base, run, -1)
