import unittest

from tools.residual.reader_coordination import POLICIES, decisions


def examples():
    scores = {k: dict(answers=1300, groups=42, relation=384, slots=[48, 0, 0, 0], switched=0)
              for k in POLICIES}
    scores["key"]["relation"] = 0
    scores["false"].update(slots=[0, 48, 0, 0], switched=192)
    for name in ("best", "best_bundle", "bundle"):
        scores[name].update(answers=1320, groups=48)
    scores["single"] = dict(answers=1100, groups=24)
    for name in ("free", "same", "dual"):
        scores[name] = dict(answers=1536, groups=96)
    return scores


def contrasts(scores):
    def effect(a, b):
        return dict(delta=a-b, gained=max(a-b, 0), lost=max(b-a, 0), retained=min(a, b), low=a-b, high=a-b)
    return {k: {n: effect(scores["bundle"][n], v[n]) for n in ("answers", "groups")}
            for k, v in scores.items() if k != "bundle"}


class GroupedAllocation(unittest.TestCase):
    def test_two_distinct_claims(self):
        s = examples()
        c = contrasts(s)
        self.assertEqual(decisions(s, c, True), dict(eligible=True, coordination=True, learned=True,
                                                     headroom=20, insufficient=False))
        for flag in ("coordination", "learned"):
            self.assertFalse(decisions(s, c, False)[flag])
        c["local"]["answers"]["low"] = -32
        self.assertTrue(decisions(s, c, True)["coordination"])
        c["local"]["answers"]["low"] = -33
        self.assertFalse(decisions(s, c, True)["coordination"])
        self.assertTrue(decisions(s, c, True)["learned"])
        c = contrasts(s)
        c["random_table"]["answers"]["low"] = 0
        self.assertFalse(decisions(s, c, True)["learned"])
        self.assertTrue(decisions(s, c, True)["coordination"])
        s["request"]["groups"] = 49
        self.assertFalse(decisions(s, contrasts(s), True)["learned"])
        s["request"].update(groups=48, answers=1305)
        self.assertTrue(decisions(s, contrasts(s), True)["insufficient"])
        self.assertFalse(decisions(s, contrasts(s), True)["learned"])

    def test_missing_mismatched_or_impossible(self):
        for name, change in (("wrong", dict(relation=0)), ("bundle", dict(switched=1)),
                             ("order", dict(relation=3)), ("false", dict(switched=0)),
                             ("best_bundle", dict(answers=1319))):
            s = examples()
            s[name].update(change)
            with self.assertRaises(ValueError):
                decisions(s, contrasts(s), True)
        s = examples()
        del s["opposite"]
        with self.assertRaises(ValueError):
            decisions(s, contrasts(s), True)
        s = examples()
        c = contrasts(s)
        c["wrong"]["groups"]["gained"] += 1
        with self.assertRaises(ValueError):
            decisions(s, c, True)

    def test_four_frozen_readers(self):
        import json

        from sss.records import file_sha256
        from tools.residual.reader_coordination import ROOT, audit

        path = ROOT/"coordination1.json"
        self.assertEqual(file_sha256(path), "ffa5160a653cfef1698d20e179f4450b6c77b4fc16d110965f2c43fde3a484ec")
        rows = json.loads(path.read_bytes())
        flags = audit(rows)
        self.assertEqual([r["eligible"] for r in flags], [False, True, True, False])
        self.assertEqual([r["coordination"] for r in flags], [False, False, True, False])
        self.assertFalse(any(r["learned"] for r in flags))
        repeat = rows[2]
        self.assertEqual([repeat["scores"][k]["groups"] for k in ("bundle", "local", "false", "request")],
                         [49, 12, 5, 49])
        self.assertEqual(repeat["effects"]["request"]["answers"],
                         dict(delta=2, low=-21, high=25, retained=1151, gained=144, lost=142))
        repeat["reruns"] += 1
        with self.assertRaises(ValueError):
            audit(rows)
