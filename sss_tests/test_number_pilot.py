import json
import unittest
from xml.etree import ElementTree

from sss.records import file_sha256
from tools.residual.number_pilot import audit, chart, PUBLIC


class PairedPilot(unittest.TestCase):
    def test_replay(self):
        path = PUBLIC/"pilot.json"
        self.assertEqual(file_sha256(path), "764b665531eabc39dd3eaf8ecaa0f99157b058e37ae035b9f2ad9e2d5e194456")
        data = json.loads(path.read_bytes())
        audit(data)
        for start, first in (("zero", 384), ("continue", 64)):
            rows = data["routed"][start]["rows"]
            self.assertEqual(next(row["step"] for row in rows
                                  if row["story"]["location"][1]+row["count"]["location"][1] == 48), first)
            self.assertFalse(any(r["story"]["learned"][1] for r in rows))
            self.assertFalse(any(r["clean"]["words"] or r["clean"]["digits"]
                                 for r in data["numbers"][start]["rows"]))
        rows = data["routed"]["continue"]["rows"][-3:]
        self.assertEqual([r["count"]["learned"][1] for r in rows], [12, 20, 9])
        self.assertEqual([r["count"]["oracle"][1] for r in rows], [13, 20, 9])
        self.assertEqual(data["color"]["continue"]["both"], 1)
        svg = chart(data)
        ElementTree.fromstring(svg)
        self.assertEqual(svg, (PUBLIC/"pilot.svg").read_text())
        rows[-1]["count"]["oracle"][1] = 24
        with self.assertRaises(ValueError):
            audit(data)
