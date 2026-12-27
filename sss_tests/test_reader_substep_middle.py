import unittest

from tools.residual.reader_substeps_middle import stall_windows, sustained


class MiddleRetention(unittest.TestCase):
    def test_sharp_endpoints_on_every_subset_of_six_groups(self):
        for n in range(7):
            counts = {}
            for first in range(1 << n):
                for last in range(1 << n):
                    pair = first.bit_count(), last.bit_count()
                    counts.setdefault(pair, set()).add((last & ~first).bit_count())
            for pair, values in counts.items():
                lo, hi = sustained(n, *pair)
                self.assertEqual(values, set(range(lo, hi+1)))

    def test_reject_wrong_intersection(self):
        for case in ((2, -1, 0), (0, 0, 1), (3, 4, 2), (1, 1, -1)):
            with self.assertRaises(ValueError):
                sustained(*case)

    def test_interleaving_changes_the_composition_interval(self):
        points = [(192, 144), (196, 151), (2304, 1728)]
        self.assertEqual(stall_windows(points, "direct"), (True, False, False, False))
        self.assertEqual(stall_windows(points, "interleaved"), ("—",)*4)
        with self.assertRaises(ValueError):
            stall_windows(points[:2], "direct")
        with self.assertRaises(ValueError):
            stall_windows(points, "staged")

    def test_permutation_counts_on_verified_staged_endpoint(self):
        from tools.residual.reader_substeps_middle import cohort, permutation_audit

        runs = cohort("packet", "staged", 36864)
        rows = permutation_audit((("staged", runs),)).splitlines()[2:]
        self.assertEqual(len(rows), 9)
        for row in rows:
            seed, panel, name, *counts = row.strip("|").split("|")
            n, original, reordered, both, lost, gained, familiar, ba = map(int, counts)
            self.assertEqual(name, "staged")
            self.assertEqual(n, 3072 if panel == "practice" else 2304)
            self.assertEqual((original, reordered, lost), (both+lost, both+gained, familiar+ba))
            if (int(seed), panel) == (7612, "fresh"):
                self.assertEqual((original, familiar), (1727+23, 1727-1722))

    def test_packet_direct_third_reading(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_middle import SEEDS, report
        from tools.residual.reader_substeps_trajectories import ROOT

        pins = (
            "0b2fe05c15232895702b6f22b69db27eebead35a57c2a47f0e8b38773b02000d",
            "abfa411efeb033947ad64eaac0c10e145b68fb386cedfc2cdf336950b63e5543",
            "719c88351d8b7ca968147ac26fa5162646a63aa269ec2d6884e9d0b3fdb054ac",
        )
        for seed, pin in zip(SEEDS, pins, strict=True):
            name = f"compare-{seed}-packet-direct-36864.json"
            self.assertEqual(file_sha256(ROOT/name), pin)
        text = (ROOT/"DIRECT-PACKET-36864.md").read_text()
        for table in report("packet", "direct").values():
            self.assertIn(table, text)

    def test_sequence_direct_third_reading(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_middle import SEEDS, report
        from tools.residual.reader_substeps_trajectories import ROOT

        pins = (
            "3470f05a57aecfd5b269a6da2faa982dd43f17fbad1c1c51e6343d337c0d0a15",
            "7e98a5fce2e6caf32a58a5a45137e5952c51f81b888cc1ffd03ef40f9871e905",
            "4a77ddc7f7fc7c89536dc05c16ad6f68a1494d9dd1f297079d3b2e6a5ff3a28b",
        )
        for seed, pin in zip(SEEDS, pins, strict=True):
            name = f"compare-{seed}-sequence-direct-36864.json"
            self.assertEqual(file_sha256(ROOT/name), pin)
        text = (ROOT/"DIRECT-SEQUENCE-36864.md").read_text()
        for table in report("sequence", "direct").values():
            self.assertIn(table, text)


class PromptChanges(unittest.TestCase):
    def test_key_only_bounds_cover_all_intersections(self):
        from tools.residual.reader_substeps_middle import only_key_bounds

        for n in range(7):
            groups = {}
            for keys in range(1 << n):
                for flips in range(1 << n):
                    sizes = keys.bit_count(), flips.bit_count()
                    groups.setdefault(sizes, set()).add((keys & flips).bit_count())
            for sizes, possible in groups.items():
                lo, hi = only_key_bounds(n, *sizes)
                self.assertEqual(possible, set(range(lo, hi+1)))
        for args in ((1, 2, 0), (3, 1, -1), (0, 0, True)):
            with self.assertRaises(ValueError):
                only_key_bounds(*args)

    def test_changing_prompt_does_not_always_change_the_target(self):
        from tools.residual.reader_substeps_middle import prompt_changes

        # Four correct pairs. Of the remaining six, five have only the key right.
        panel = dict(fields={"29": dict(stages=[dict(exact=4)]), "30": dict(stages=[dict(exact=9)])},
                     selection=dict(conflict=dict(n=7, changed=6, both=3, membership=dict(strict=1)),
                                    coincide=dict(n=3, changed=2, both=1, membership=dict(strict=0))))
        self.assertEqual(list(prompt_changes(panel, 10)), [
            ("conflict", 7, 6, 3, 3, 2, 3, 1), ("coincide", 3, 2, 1, 2, 1, 2, 0)])
        for name, bad in (("conflict", 2), ("coincide", 3)):
            cell = panel["selection"][name]
            saved, cell["changed"] = cell["changed"], bad
            with self.assertRaisesRegex(ValueError, "prompt flips"):
                list(prompt_changes(panel, 10))
            cell["changed"] = saved

    def test_packet_interleaved_third_reading(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_middle import SEEDS, report
        from tools.residual.reader_substeps_trajectories import ROOT

        pins = (
            "e32f4f713560b2fbc50dd26e5368563ac7ed8047d2c81997bd6bc4f84213fb0c",
            "17a38dbe7360751994392153c477be9e8b4a98b3162b24a389d8d05503b55489",
            "0c341745e6c86f9d9d395816620bcff6f959d0bfa745c0e0cc65809a67f86a58",
        )
        for seed, pin in zip(SEEDS, pins, strict=True):
            name = f"compare-{seed}-packet-interleaved-36864.json"
            self.assertEqual(file_sha256(ROOT/name), pin)
        text = (ROOT/"INTERLEAVED-PACKET-36864.md").read_text()
        for table in report("packet", "interleaved").values():
            self.assertIn(table, text)

    def test_sequence_interleaved_third_reading(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_middle import SEEDS, report
        from tools.residual.reader_substeps_trajectories import ROOT

        pins = (
            "d9f9178019c2e98f60f447a2876986ef677e40d296bc30703ed73ea379dda1d3",
            "2c3af3f2ca2f17bb1ec8004e346551de77d1d8685e007155bb356cd62b5853b0",
            "25544ce334c6c3b7bc1f626f2c026ea3abc670a86d04decaa06a75e430baf2de",
        )
        for seed, pin in zip(SEEDS, pins, strict=True):
            name = f"compare-{seed}-sequence-interleaved-36864.json"
            self.assertEqual(file_sha256(ROOT/name), pin)
        text = (ROOT/"INTERLEAVED-SEQUENCE-36864.md").read_text()
        for table in report("sequence", "interleaved").values():
            self.assertIn(table, text)
