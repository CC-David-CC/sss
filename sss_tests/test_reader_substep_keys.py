from copy import deepcopy
import unittest

from tools.residual.reader_substeps_keys import PAIRS, transitions


class MatchedCounts(unittest.TestCase):
    def test_unrealizable_intersections(self):
        def counts(overlap):
            return dict(kept=overlap, gained=2-overlap, lost=2-overlap)
        arms = {a: dict(exact=2, strict=2) for a in ("native", "correct", "swapped")}
        changes = {a+"_to_"+b: dict(exact=counts(1), strict=counts(1)) for a, b in PAIRS}
        transitions(arms, changes, 3)
        # Native can't agree perfectly with both arms if they disagree.
        bad = deepcopy(changes)
        for b in ("correct", "swapped"):
            bad["native_to_"+b] = dict(exact=counts(2), strict=counts(2))
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            transitions(arms, bad, 3)
        bad = deepcopy(changes)
        bad["native_to_correct"]["strict"] = counts(2)
        with self.assertRaisesRegex(ValueError, "Strict overlap"):
            transitions(arms, bad, 3)
        changes["native_to_correct"]["exact"]["kept"] = 0
        with self.assertRaisesRegex(ValueError, "Unmatched"):
            transitions(arms, changes, 3)

class FrozenReaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools.residual.reader_substeps_keys import load
        cls.data = load()

    def test_sources_and_tables(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_keys import ROOT, report

        pins = {
            7612: "1eb64b3d8966760612119a7bcb6353bba56745a9dc05fb427fc2904ba965fb64",
            7613: "87add129a6e2028b492c54012b0f6b43942eb5e609a32c2c7bae7782e58d2305",
            7614: "8d9d2ad653447fbd28fda5f2a38c7e2dca666fa00efc59635040c2c57c93eae8",
        }
        for s, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/f"key-access-{s}.json"), pin)
        text = (ROOT/"KEYS.md").read_text()
        for t in report(self.data).values():
            self.assertEqual(text.count(t), 1)
        with self.assertRaisesRegex(ValueError, "Missing"):
            report({7612: self.data[7612]})

    def test_sham_and_reference(self):
        from tools.residual.reader_substeps_keys import verify
        from tools.residual.reader_substeps_trajectories import history

        original = history(7612, "packet", "staged")[-1]
        for key in ("checkpoint", "model"):
            with self.assertRaisesRegex(ValueError, "Different reader"):
                verify(dict(self.data[7612], **{key: "wrong"}), original)
        for field, mode, match in (("first", "sham", "Bad sham"), ("source", "swapped", "Invalid key swap"),
                                  ("first", "correct", "Invalid decomposition")):
            changed = deepcopy(self.data[7612])
            changed["cells"]["familiar"]["arms"][mode][field] += 1
            with self.assertRaisesRegex(ValueError, match):
                verify(changed, original)
        changed = deepcopy(self.data[7612])
        for mode in ("native", "sham"):
            changed["cells"]["omitted"]["arms"][mode]["second"] += 1
        with self.assertRaisesRegex(ValueError, "Native mismatch"):
            verify(changed, original)
