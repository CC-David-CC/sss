import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from sss.records import file_sha256
from tools.residual import packet_replication as p
from tools.residual.packet_replication_chart import figure


def total(row, field="joint"):
    return row["count_"+field]+row["story_"+field]


class PacketReplication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lookup = p.read(p.LOOKUP, p.HEADER, p.validate_lookup)
        cls.rows = p.read(p.SELECT, p.R_HEADER, p.validate_selection)

    def test_coverage_and_chart(self):
        self.assertEqual(file_sha256(p.LOOKUP), "767e5129318b419435b69826a107debbea1610b4fb1bf331fbe6fd1502a52eed")
        self.assertEqual(file_sha256(p.SELECT), "8557a0fd3ca11d72e82ff10ed6a80613d60c7ccdb1c5b8e20eca28d291ce2d84")
        self.assertEqual(len(self.lookup), 190)
        self.assertEqual(len(self.rows), 286)
        self.assertEqual(len(set(p.jobs())), 30)
        svg = figure()
        self.assertEqual(svg, (p.PUBLIC/"row-learning.svg").read_text())
        self.assertEqual(len(ElementTree.fromstring(svg).findall(".//{*}polyline")), 10)

    def test_weights_crossed_with_order(self):
        for (seed, order), scores, located, complete in [
                ((7310, 7310), [30, 43, 47], 96, 95), ((7310, 7311), [0]*3, 92, 0),
                ((7311, 7310), [0]*3, 96, 0), ((7311, 7311), [42, 48, 48], 96, 96)]:
            key = ("packet", seed, order, "clean")
            self.assertEqual([self.lookup[(*key, t, "dev")]["clean_groups"] for t in p.STEPS], [0]*6+scores)
            r = self.lookup[(*key, 12288, "fresh")]
            self.assertEqual((r["clean_location"], r["clean_groups"]), (located, complete))
            self.assertEqual(r["reorder_groups"], 96 if seed == order else 0)
        for model, s, clean, reorder in [("packet", 7311, 96, 0), ("sequence", 7311, 0, 0),
                                         ("packet", 7312, 0, 94), ("packet", 7313, 96, 96)]:
            for k, expected in zip(p.ARMS, [clean, 0, 0, reorder], strict=True):
                r = self.lookup[model, s, s, k, 12288, "fresh"]
                self.assertEqual((r["clean_groups"], r["blind_groups"], r["shuffled_groups"]),
                                 (expected, 0, 0))

    def test_first_sweeps_and_regression(self):
        for s, start, locate, joint, end in [
                (7311, "zero", 512, 3072, 48), (7311, "continue", 64, 4096, 48),
                (7312, "zero", 512, 4096, 45), (7312, "continue", 32, 8192, 48)]:
            taught = [self.rows["original", s, start, "taught", t] for t in p.READINGS]
            for field, expected in (("joint", joint), ("location", locate)):
                self.assertEqual(next(r["step"] for r in taught if total(r, field) == 48), expected)
            self.assertEqual(total(taught[-1]), end)
            free = self.rows["original", s, start, "free", 12288]
            self.assertEqual(total(free), int((s, start) == (7311, "continue")))
            if (s, start) != (7312, "continue"):
                self.assertEqual(total(self.rows["original", s, start, "withdraw", 12288]), 0)
        self.assertNotIn(("original", 7312, "continue", "withdraw", 12288), self.rows)
        for k, expected in (("taught", [24, 24, 48, 34, 47]), ("withdraw", [24, 0, 0, 0, 0])):
            rows = [self.rows["repeat", 7312, "continue", k, t] for t in (384, 512, 3072, 4096, 12288)]
            self.assertEqual(list(map(total, rows)), expected)
            self.assertEqual(total(rows[-1], "oracle"), 47 if k == "taught" else 4)
            self.assertTrue(all(total(rows[-1], key) == 0 for key in ("wrong", "blind", "shuffled")))

    def test_reject_changed_counts_and_prefix(self):
        for data, header, validate, key, field, changed in [
                (self.lookup, p.HEADER, p.validate_lookup, ("packet", 7310, 7310, "clean", 0, "dev"),
                 "blind_distinct", 2),
                (self.rows, p.R_HEADER, p.validate_selection, ("repeat", 7312, "continue", "withdraw", 384),
                 "count_wrong", 1)]:
            raw = [[r[k] for k in header] for r in data.values()]
            with self.assertRaises(ValueError):
                validate(raw[:-1])
            raw[list(data).index(key)][header.index(field)] = changed
            with self.assertRaises(ValueError):
                validate(raw)

    def test_reject_mismatched_checkpoint_receipts(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            name = "route-test"
            path = root/"out"/name
            path.mkdir(parents=True)
            log = path.with_suffix(".log")
            lines = ["{}"]
            for t in (384, 1536, 6144, 12288):
                item = path/f"step-{t}.pt"
                item.write_bytes(str(t).encode())
                lines.append(json.dumps(dict(step=t, checkpoint=file_sha256(item))))
            log.write_text("\n".join(lines))
            receipt = dict(p.inputs(root, [name]))
            self.assertEqual(len(p.log_rows(root, name, receipt)), 5)
            receipt[name]["steps"][384] = "changed"
            with self.assertRaises(ValueError):
                p.log_rows(root, name, receipt)
            item.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                dict(p.inputs(root, [name]))
