import unittest

from sss.records import file_sha256
from tools.residual.reader_substeps_switch import load, report
from tools.residual.reader_substeps_fields import ROOT


class MatchedComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arms = load()

    def test_frozen_sequence_measurements(self):
        pins = {
            7612: ("00ad849a7119955624c19997262fed0670c988c4b1b8b9f70ba24886cce64567",
                   "869ca06e42c6ab4b4d37696943f4f697996feb8a56dcf67244d1232bbf8959e1"),
            7613: ("e43f1cae532e556d24c559b8c3eb671aa0ccc09bc908e7d47b050f0fc14ff4ac",
                   "bab32d6d16a35adc211fa4343dc759082e8bcebb5745e1394f51eb076f9e523a"),
            7614: ("1993a7914ca31d10e827910e2a712dd300da7a820246dfb0c442a462c6685893",
                   "fb4c3c90372f16a93d6bf9c75d146138998dd2f3f01d27cfe0de7f03093f103d"),
        }
        for seed, (pin, checkpoint) in pins.items():
            src = ROOT/f"compare-{seed}-sequence-staged-36864.json"
            self.assertEqual(file_sha256(src), pin)
            block = self.arms["sequence"][seed][-1]
            self.assertEqual(block["sha256"], checkpoint)
            self.assertEqual(sum(r["interval"]["C"]["count"] for r in block["rows"]), 12288)
            self.assertEqual(block["design"]["tokens"], 9830400)
            for k in (b'"outputs"', b'"groups"', b'/mnt/', b'/home/'):
                self.assertNotIn(k, src.read_bytes())

    def test_paired_tables_and_restarts(self):
        text = (ROOT/"SWITCH.md").read_text()
        tables = report(self.arms)
        for t in tables.values():
            self.assertEqual(text.count(t), 1)
        self.assertIn("|7612|sequence|familiar|2129|1572|1573|378|", tables["acquisition"])
        self.assertIn("|7613|sequence|familiar|317|162|166|0|", tables["acquisition"])

    def test_missing_duplicated_or_reordered(self):
        with self.assertRaisesRegex(ValueError, "Missing pair"):
            report({"sequence": self.arms["sequence"]})
        with self.assertRaisesRegex(ValueError, "Mismatched arm"):
            report(dict(self.arms, packet=self.arms["sequence"]))
        change = dict(self.arms["sequence"])
        block = change[7614][-1]
        change[7614] = [*change[7614][:-1], dict(block, design=dict(block["design"], order="moved"))]
        with self.assertRaisesRegex(ValueError, "paired order"):
            report(dict(self.arms, sequence=change))
