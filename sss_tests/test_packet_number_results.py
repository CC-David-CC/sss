import json
import unittest
from copy import deepcopy
from xml.etree import ElementTree

from sss.records import file_sha256
from tools.residual import corruption_results as lookup
from tools.residual.number_chart import figure
from tools.residual.number_results import PUBLIC, NUMERIC, ROUTED, READINGS, SEEDS, STARTS, read, validate


class PacketNumberResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = read(PUBLIC/"numbers.csv", NUMERIC)
        cls.s = read(PUBLIC/"selection.csv", ROUTED)
        cls.l = lookup.read()

    def test_tables_and_figure(self):
        for path, expected in [
            (PUBLIC/"numbers.csv", "27026a848d45682c63b4acdb6a7a0765b9fb357dad8f3fe62e8e85c41d1a432b"),
            (PUBLIC/"selection.csv", "180f296366700bead7055e83d2daae6e9a674164c18e76b5e3310b379b3c172c"),
            (lookup.FOLDER/"lookup.csv", "2ee4bf71937bf86d28ce76011728f4247011450e7a7cee3e376a7600cbdf6b04")
        ]:
            self.assertEqual(file_sha256(path), expected)
        svg = figure(self.n, self.s)
        self.assertEqual((PUBLIC/"number-results.svg").read_text(), svg)
        self.assertEqual(len(ElementTree.fromstring(svg).findall(".//{*}polyline")), 10)

    def test_joint_sweeps_and_withdrawal(self):
        for start, locate, solve, color, switch in [
                ("zero", 512, 8192, 6144, 0), ("continue", 64, 2048, 8192, 17)]:
            prefix = "route-7310-"+start+"-"
            base = self.s[prefix+"taught"]
            for name, first in (("location", locate), ("learned", solve), ("joint", solve)):
                self.assertEqual([t for t, r in base.items() if r["story_"+name]+r["count_"+name] == 48],
                                 [t for t in READINGS if t >= first])
            varied = self.s[prefix+"taught-varied"]
            self.assertEqual([t for t, r in varied.items() if r["learned"] == 48],
                             [t for t in READINGS if t >= color])
            self.assertEqual(base[12288]["learned"], 0)
            old = self.s[prefix+"withdraw"][384]
            self.assertEqual(old["count_joint"]+old["story_joint"], switch)
            for method in ("withdraw", "free", "blind", "shuffled"):
                last = self.s[prefix+method][12288]
                self.assertEqual(last["story_learned"]+last["count_learned"], 0)

    def test_language_effect_and_free_generation(self):
        replay = json.loads((PUBLIC/"endpoint-replay.json").read_text())
        self.assertEqual(len(replay), 12)
        for run, result in replay.items():
            if run in self.n:
                end = self.n[run][12288]
                self.assertEqual(result, [end["clean_two_digits"], end["clean_two_words"]])
            else:
                end = self.s[run][12288]
                self.assertEqual((result["found"], result["groups"]), (end["found"], end["learned"]))
        self.assertEqual(replay["route-7310-zero-taught"]["by_color"], [48, 1, 4])
        for seed, story in zip(SEEDS, ([29, 44], [22, 44], [34, 45]), strict=True):
            rows = [self.n[f"num-{seed}-packet-{s}-mixed"] for s in STARTS]
            self.assertEqual([r[12288]["clean_story"] for r in rows], story)
        both = {k for k, r in replay.items() if r == [1, 1]}
        self.assertEqual(both, {"num-7311-packet-continue-mixed", "num-7310-sequence-continue-mixed",
                                "num-7310-sequence-zero-mixed"})

    def test_lookup_training_and_assessment(self):
        for device, arm in lookup.RUNS:
            a = self.l[device, arm, 12288, "fresh", 24, "clean"]
            self.assertEqual(a["groups"], 96 if arm == "clean" else 0)
            self.assertEqual(a["location"], 96 if arm in ("clean", "reorder") else 0)
        self.assertEqual([self.l["cuda", "clean", 12288, "development", size, "clean"]["groups"]
                          for size in (1, 4, 24)], [0, 19, 48])
        self.assertEqual([self.l["cuda", "clean", t, "development", 24, "clean"]["groups"]
                          for t in lookup.STEPS], [0, 0, 0, 0, 0, 0, 42, 48, 48])

    def test_reject_drift(self):
        rows = [r for run in self.s.values() for r in run.values()]
        with self.assertRaises(ValueError):
            validate(rows[:-1], ROUTED)
        for field, value in (("fixed", 1), ("learned", 49), ("story_blind", 1)):
            changed = deepcopy(rows)
            changed[0][field] = value
            with self.assertRaises(ValueError):
                validate(changed, ROUTED)
        bad = [list(key)+list(values.values()) for key, values in self.l.items()]
        bad[-3][9] = 1
        with self.assertRaises(ValueError):
            lookup.verify(bad)
