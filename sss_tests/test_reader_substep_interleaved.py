import unittest
from random import Random

from tools.residual.reader_substeps_interleaved import SEEDS, prompts


class Exposure(unittest.TestCase):
    def test_replay_whole_epochs_and_partial_field_bank(self):
        # Five complete field epochs, then the first 1,536 requests of epoch six.
        for seed in SEEDS:
            rng = Random(seed)
            for _ in range(6):
                epoch = rng.sample(range(4608), 4608)
            count = prompts(seed)
            self.assertEqual(sum(count.values()), 98304)
            self.assertEqual((count["V"], count["C"]), (24576, 49152))
            for i, p in enumerate((26, 29, 30)):
                extra = sum(i*1536 <= k < (i+1)*1536 for k in epoch[:1536])
                self.assertEqual(count[p], 5*1536+extra)
        with self.assertRaises(ValueError):
            prompts(7615)


class RecordedInterleaving(unittest.TestCase):
    def test_packet_tables_and_failed_controls(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_fields import ROOT
        from tools.residual.reader_substeps_curricula import report as comparison
        from tools.residual.reader_substeps_interleaved import report

        body = (ROOT/"INTERLEAVED-FIRST.md").read_text()
        for seed, pin in zip(SEEDS, (
            "42156af5f214219aba4ff88ff005998be8cf04398f61e892aab5598f5f03c085",
            "7b5489d0a95ce6a68a0726fbdb9c423b84945f1970dc37b8a3bf9b596069c67e",
            "db62478544498df4342ad6057d27c6b3c10f72d6a834f2194d7713977c8b23b2",
        ), strict=True):
            self.assertEqual(file_sha256(ROOT/f"compare-{seed}-packet-interleaved-12288.json"), pin)
        tables = report("packet")
        for item in tables.values():
            self.assertIn(item, body)
        pair = comparison("packet", "interleaved", 12288)
        for key in ("budget", "paths", "native", "causal"):
            self.assertIn(pair[key], body)
        self.assertIn("|7612|26|304|13|64|279|", tables["controls"])
        self.assertEqual(tables["controls"].count("|1|5760|1152|0|0|0|"), 6)
        self.assertEqual(pair["causal"].count("|1|10368|"), 2)
        self.assertEqual(pair["causal"].count("|1|3456|"), 2)
