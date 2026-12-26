import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_chain import reference
from sss.suites.ascii_school.reader_fanout import controls, expected, requests
from sss.suites.ascii_school.reader_fanout_fresh import PANEL, panel
from sss.suites.ascii_school.reader_relay import fresh, items
from tools.residual.reader_fanout import contrasts
from tools.residual.reader_fanout_fresh import FIRST, audit, exact, source


class Content(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = panel()
        cls.bank = items(cls.examples)

    def test_separation(self):
        seen = {topology(r["original"].rows) for r in fresh()+self.examples}
        self.assertEqual(len(seen), 96)
        self.assertEqual(digest([v.tokens() for v in self.bank.values()]), PANEL)
        cases = list(requests(self.bank))
        gold = [expected(cases, reference(self.bank), active) for active in (False, True)]
        checks = controls(cases, self.bank, gold)
        self.assertEqual([v["strict"] for v in checks.values()], [6912, 0, 0, 0, 6912])

    def test_wrong_stop_and_reordering(self):
        cache = reference(self.bank)
        first = next(iter(cache))
        cache[first] = None
        counts = exact(cache, self.bank)
        self.assertEqual(counts["original"], dict(exact=2303, malformed=1))
        self.assertEqual(counts["recoded"], dict(exact=2304, malformed=0))
        with TemporaryDirectory() as d:
            path = Path(d)/"model.json"
            raw = list(cache.values())
            record = dict(responses=digest(raw), private_cache=raw, calls=counts)
            path.write_text(json.dumps(record))
            self.assertEqual(source(path.parent, "model", self.bank)[1], cache)
            raw[0], raw[1] = raw[1], raw[0]
            path.write_text(json.dumps(record))
            with self.assertRaises(ValueError):
                source(path.parent, "model", self.bank)
            record["responses"] = digest(raw)
            raw[1] = 100
            with self.assertRaises(ValueError):
                exact(dict(zip(cache, raw, strict=True)), self.bank)

    def test_frozen_measurements(self):
        path = FIRST.with_name("fresh-fanout.json")
        self.assertEqual(file_sha256(path), "2268f0e12c466b65f24caeaccdb20bb1481671415f24511ac5b9c6e69b372085")
        data = json.loads(path.read_bytes())
        rows = audit(data)
        effects = contrasts(rows)
        self.assertEqual(len(rows), 36)
        self.assertEqual([v["effects"]["same"]["delta"] for v in effects.values()], [0, -72, 72, 0])
        self.assertEqual({k for k, v in rows.items() if v["overlap"]["overlap"]["strict"]}, set(effects))
        self.assertTrue(all(v["passed"] for v in effects.values()))
        data["readers"][0]["content"] = data["readers"][0]["panel"]
        with self.assertRaises(ValueError):
            audit(data)
