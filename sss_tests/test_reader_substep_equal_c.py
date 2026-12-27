from unittest import TestCase
from unittest.mock import patch

from sss.records import digest
from tools.residual import reader_substeps_equal_c as matched
from tools.residual.reader_substeps_direct_fit import block_means
from tools.residual.reader_substeps_trajectories import history


class SameComposition(TestCase):
    def test_all_c_batches_and_prompt_exposure(self):
        for seed in matched.SEEDS:
            ledger = matched.exposure(seed)
            for name, end in matched.STEPS.items():
                pin, counts = ledger[name]
                expected = matched.batches(seed, name, end)
                self.assertEqual(pin, digest(expected))
                self.assertEqual(counts["C"], 98304)
                self.assertEqual(counts["V"], (end-12288)*4)
                for j, prompt in enumerate(matched.FIELDS):
                    self.assertEqual(counts[prompt], sum(j*1536 <= i < (j+1)*1536
                                     for t, ids in expected if t == "F" for i in ids))

    def test_count_preserving_change_rejected(self):
        real = matched.batches

        def changed(seed, name, end):
            plan = real(seed, name, end)
            if name == "interleaved":
                plan[-2], plan[-1] = plan[-1], plan[-2]
            return plan

        with patch.object(matched, "batches", changed), self.assertRaisesRegex(ValueError, "ordered examples"):
            matched.exposure(7613)

    def test_missing_native_baseline_and_field_parent(self):
        direct = history(7612, "packet", "direct", 12288)
        staged = history(7612, "packet", "staged", 36864)
        for family in ("familiar", "omitted"):
            self.assertEqual(matched.within_history(direct, family)[2:], ("—", "—"))
            kept = staged[-1]["rows"][-1]["scores"]["fresh"]["native"]["cells"][family]["change"]["retained"]
            self.assertEqual(matched.within_history(staged, family)[-1], kept)

    def test_recorded_composition_means(self):
        direct = history(7612, "packet", "direct", 12288)
        self.assertEqual(matched.composition_means(direct), block_means(direct[0]))
        mixed = history(7612, "packet", "interleaved", 12288)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            matched.composition_means(mixed)

    def test_unequal_intervals_and_swapped_task_counts(self):
        def interval(n, loss):
            return {"V": {"count": n}, "F": {"count": n}, "C": {"count": 2*n, "mean": [loss]*14}}

        rows = [{"step": 6144, "interval": interval(1536, 1)},
                {"step": 24576, "interval": interval(4608, 3)}]
        blocks = [{"design": {"start": 0, "schedule": "interleaved"}, "rows": rows}]
        self.assertEqual(matched.composition_means(blocks), (2.5,)*14)
        rows[0]["interval"]["V"]["count"] += 1
        rows[0]["interval"]["F"]["count"] -= 1
        with self.assertRaisesRegex(ValueError, "task counts"):
            matched.composition_means(blocks)

    def test_packet_measured_histories(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_curricula import report
        from tools.residual.reader_substeps_trajectories import ROOT

        pins = (
            "1e3479c18714937d3f0b5c04d0f15bef696bdf6b502eb0ac0e12b5b24cf9cf42",
            "2f8960fc27b68fb9faf1675a9d1e9cc97dacdd089cdab7daf80cc73424ef369b",
            "6045957ea65891774952a8e9243df5c61b6f6dda066bc138576dccb210a9885e",
        )
        for seed, pin in zip(matched.SEEDS, pins, strict=True):
            self.assertEqual(file_sha256(ROOT/f"compare-{seed}-packet-interleaved-24576.json"), pin)
        body = (ROOT/"EQUAL-C-PACKET.md").read_text()
        for section in matched.report("packet").values():
            self.assertIn(section, body)
        total = report("packet", "interleaved", 24576)
        for section in ("native", "deltas"):
            self.assertIn(total[section], body)

    def test_sequence_measured_histories(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_curricula import report
        from tools.residual.reader_substeps_trajectories import ROOT

        pins = (
            "af70db5e9202d0c39cf9e93acd039927a8a736f2315272fe5045c716696628dd",
            "293a399e9035b88cdd68eb42f81f1eb4c69de7e1ed24a0d8036e2637dc07348e",
            "0cbd85f3058f3015cfa77355cadb6a907c5f52693f29fcfe20b958b3980fb632",
        )
        for seed, pin in zip(matched.SEEDS, pins, strict=True):
            self.assertEqual(file_sha256(ROOT/f"compare-{seed}-sequence-interleaved-24576.json"), pin)
        body = (ROOT/"EQUAL-C-SEQUENCE.md").read_text()
        for section in matched.report("sequence").values():
            self.assertIn(section, body)
        total = report("sequence", "interleaved", 24576)
        for section in ("native", "deltas"):
            self.assertIn(total[section], body)
