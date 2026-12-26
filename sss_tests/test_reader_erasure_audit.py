import unittest

from tools.residual.reader_erasure import ARMS, PAIRS, assess


def example(**overrides):
    groups = dict.fromkeys(ARMS, 3)
    groups.update(free=48, same=48, dual=48)
    groups.update(overrides)
    effects = {}
    for key in PAIRS:
        a, b = (groups[x] for x in key.split("-"))
        effects[key] = dict(delta=a-b, low=a-b, high=a-b, retained=min(a, b),
                            gained=max(0, a-b), lost=max(0, b-a))
    return groups, effects


class ErasureAudit(unittest.TestCase):
    def test_both_hypotheses_and_ambiguous_outcomes(self):
        self.assertEqual(assess(*example(zero=44), True),
                         dict(controls=True, eligible=True, erase=True, rewrite=False))
        self.assertTrue(assess(*example(), True)["rewrite"])
        self.assertFalse(assess(*example(mean=46), True)["rewrite"])
        self.assertFalse(assess(*example(zero=47, current=46), True)["erase"])
        self.assertFalse(assess(*example(zero=48, zero_offset=48), True)["erase"])
        self.assertFalse(assess(*example(dual_offset=44), True)["eligible"])
        self.assertFalse(assess(*example(free=43), True)["eligible"])
        self.assertFalse(assess(*example(zero=48), False)["erase"])

    def test_uncertainty_and_sham_turnover(self):
        groups, effects = example(zero=48)
        effects["zero-single"]["low"] = 0
        self.assertFalse(assess(groups, effects, True)["erase"])
        effects["sham-single"].update(retained=2, gained=1, lost=1)
        with self.assertRaises(ValueError):
            assess(groups, effects, True)
        effects.pop("sham-single")
        with self.assertRaises(ValueError):
            assess(groups, effects, True)

    def test_frozen_readers(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_erasure import check, references

        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/erasure1.json"
        self.assertEqual(file_sha256(path), "e0236a51b2795ce5f5563d6b07089fde282ec9e9455f5078501b278691c09492")
        refs = [r for r in references() if r["cell"].startswith("packet")]
        self.assertEqual(len(refs), 4)
        for row, ref in zip(json.loads(path.read_bytes()), refs, strict=True):
            primary = row["mode"] == "repeat"
            self.assertEqual(check(row, ref), dict(controls=True, eligible=primary, erase=primary, rewrite=False))
            scores = row["scores"]
            if primary:
                self.assertEqual(scores["single"]["by_request"], [384, 131])
                self.assertEqual(scores["zero_offset"]["groups"], 0)
                self.assertEqual(row["effects"]["early-late"],
                                 dict(delta=-44, low=-47, high=-40, retained=4, gained=0, lost=44))
                for name in ("zero", "mean", "dual", "late"):
                    self.assertEqual(scores[name]["by_request"], [384, 384])
                    self.assertEqual(scores[name]["edits"]["order"], dict(both=384, flips=0))
                for name in ("dual-zero", "dual-mean"):
                    self.assertEqual(row["effects"][name]["retained"], 48)
                row["scores"]["sham"]["by_request"] = [383, 132]
                with self.assertRaises(ValueError):
                    check(row, ref)
            elif row["cell"] == "packet_route":
                self.assertEqual(row["effects"]["dual-single"]["delta"], 4)
            else:
                self.assertTrue(all(s["groups"] == 0 for s in scores.values()))
