from copy import deepcopy
import unittest
from xml.etree import ElementTree

from sss.records import file_sha256
from tools.residual.dialogue_extension import LONG, PATH, ROOT, SEEDS, read, verify
from tools.residual.dialogue_extension_plot import figure


class Extension(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read()

    def test_counts_and_chart(self):
        self.assertEqual(file_sha256(PATH),
                         "7cae25129f9bceedf22db4e7163cb3c23e7f7b46daff75a2f8cb5fe04ffdf899")
        self.assertEqual(len(self.data), 18)
        graph = figure(self.data)
        self.assertEqual(graph, (ROOT/"extension.svg").read_text())
        self.assertEqual(len(ElementTree.fromstring(graph).findall(".//{*}polyline")), 36)
        for model, arm, answers, both in [
                ("packet", "early", [48, 48, 45], [0, 0, 0]),
                ("packet", "always", [48, 47, 48], [5, 8, 15]),
                ("packet", "never", [35, 0, 0], [0, 0, 0]),
                ("sequence", "early", [48, 1, 48], [0, 0, 0]),
                ("sequence", "always", [48, 48, 48], [0, 39, 43]),
                ("sequence", "never", [0, 0, 0], [0, 0, 0])]:
            last = [self.data[seed, model, arm][49152] for seed in SEEDS]
            self.assertEqual([r["answer"] for r in last], answers)
            self.assertEqual([r["joint"] for r in last], both)
            if arm == "early":
                self.assertEqual(sum(r["reason_items"] for r in last), 0)

    def test_time_and_persistence(self):
        runs = [self.data[s, "packet", "early"] for s in SEEDS]
        self.assertEqual([r[640]["answer"] for r in runs], [1, 0, 0])
        self.assertEqual([r[49152]["kept_from_640"] for r in runs], [1, 0, 0])
        self.assertEqual([next((t for t in LONG if r[t]["answer"] == 48), None)
                          for r in runs], [8192, 24576, None])
        self.assertTrue(all(r[t]["kept_since_last"] != 48 for r in runs for t in LONG))
        self.assertTrue(all(r[t]["joint"] == 0 for (_, _, arm), r in self.data.items()
                            for t in LONG if arm != "always" and t >= 640))
        late = self.data[7312, "sequence", "always"]
        self.assertEqual((late[1536]["fit_joint"], late[1536]["joint"]), (730, 0))
        self.assertEqual([late[t]["joint"] for t in LONG[-2:]], [25, 43])
        self.assertEqual(late[49152]["joint_since_last"], 23)

    def test_reject_invalid_results(self):
        rows = [list(row.values()) for run in self.data.values() for row in run.values()]
        with self.assertRaises(ValueError):
            verify(rows[:-1])
        for field, value in (("permuted_answer", 1), ("kept_since_last", 49),
                             ("joint", 1), ("answer", 49)):
            broken = deepcopy(rows)
            broken[-1][list(self.data[7312, "packet", "never"][49152]).index(field)] = value
            with self.assertRaises(ValueError):
                verify(broken)
