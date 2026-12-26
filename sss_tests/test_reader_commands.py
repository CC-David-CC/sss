import json
import unittest

from sss.suites.ascii_school.reader_chain import reference
from sss.suites.ascii_school.reader_command_graph import evaluate, targets
from sss.suites.ascii_school.reader_commands import fixed, pack
from sss.suites.ascii_school.reader_fanout import inputs, requests
from sss.suites.ascii_school.reader_fanout_fresh import panel
from sss.suites.ascii_school.reader_relay import items
from sss.records import file_sha256
from tools.residual.reader_commands import BASE, FIXED, audit, check_result, compare


class Commands(unittest.TestCase):
    def test_compose(self):
        bank = items(panel())
        truth = reference(bank)
        cases = list(requests(bank))
        gold = targets(cases, truth)
        for kind in ("solver", "always", "memorized"):
            result = evaluate(inputs(cases, truth), truth, pack(fixed(kind)), gold)
            check_result(result)
            self.assertEqual(result["strict"], 6912 if kind == "solver" else 0)
            self.assertEqual(result["commands"]["11"]["strict"], 0 if kind == "memorized" else 6912)
        result["commands"]["10"]["edits"]["recode_y"][0]["wrong_change"] += 1
        with self.assertRaises(ValueError):
            check_result(result)

    def test_withheld_results(self):
        path = BASE.with_name("commands1.json")
        self.assertEqual(file_sha256(path), "0cbabc85feae6d1bd015dac84496c62c2d3f4e7549096b44b10a6a397ffd0842")
        data = json.loads(path.read_bytes())
        for run in data["runs"]:
            self.assertNotIn("private_table", run)
            if run["arm"] in ("local", "joint"):
                expected = "solver" if run["arm"] == "local" else "memorized"
                self.assertEqual(run["rows"][-1]["decisions"], FIXED[expected])
        for _, rows in compare(data):
            self.assertEqual([v["local"] for v in rows], [6816, 6864, 6912, 6768])
            self.assertTrue(all(v["advantage"] and v["practical"] and not v["joint"] for v in rows))
        data["runs"][1]["rows"][0]["model"] = "0"*64
        with self.assertRaises(ValueError):
            audit(data)
