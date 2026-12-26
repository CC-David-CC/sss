import unittest

from tools.residual.reader_cache import ARMS, assess, replay


def contrast(groups):
    a = groups["pair"]
    return {k: dict(delta=a-b, low=a-b, high=a-b, retained=min(a, b),
                    lost=max(0, b-a), gained=max(0, a-b)) for k, b in groups.items() if k != "pair"}


class CacheEvidence(unittest.TestCase):
    def test_independent_questions(self):
        groups = dict.fromkeys(ARMS, 39)
        groups.update(pair=44, full=48, free=48)
        diff = contrast(groups)
        self.assertEqual(assess(groups, diff, True), dict(eligible=True, renewal=True, second=True))
        self.assertFalse(any(assess(groups, diff, False).values()))
        diff["single"]["low"] = 0
        self.assertEqual(assess(groups, diff, True), dict(eligible=True, renewal=True, second=False))
        diff["shift"]["low"] = 0
        self.assertFalse(assess(groups, diff, True)["renewal"])
        groups["full"] = 43
        self.assertFalse(assess(groups, contrast(groups), True)["eligible"])
        groups.update(full=48, pair=43, shift=0, stale=0, sham=0)
        self.assertFalse(assess(groups, contrast(groups), True)["renewal"])
        diff = contrast(groups)
        diff["stale"]["gained"] += 1
        with self.assertRaises(ValueError):
            assess(groups, diff, True)
        with self.assertRaises(ValueError):
            assess(groups, {}, True)

    def test_logit_tolerance_and_sham(self):
        data = {k: dict(changed=0, outside=0, maximum=.000011) for k in ("stale", "full", "free", "sham")}
        self.assertTrue(replay(data))
        data["sham"].update(outside=1, maximum=.001)
        self.assertTrue(replay(data))
        data["sham"]["changed"] = 1
        self.assertFalse(replay(data))
        data["sham"]["changed"] = 0
        data["full"].update(outside=1, maximum=.001)
        self.assertFalse(replay(data))
        data["full"]["outside"] = 0
        data["free"]["changed"] = 1
        self.assertFalse(replay(data))
        del data["free"]
        with self.assertRaises(ValueError):
            replay(data)

    def test_frozen_readers_and_component_edits(self):
        import json

        from sss.records import file_sha256
        from tools.residual.reader_cache import check, references
        from tools.residual.reader_exchange import ROOT

        path = ROOT/"cache1.json"
        self.assertEqual(file_sha256(path), "caccb91402782c6be9b715b65d0fd3a6ee9878575c3a8c21e5b78ea31bee8710")
        refs = [r for r in references() if r["cell"].startswith("packet")]
        rows = json.loads(path.read_bytes())
        flags = [check(r, ref) for r, ref in zip(rows, refs, strict=True)]
        self.assertEqual([f["eligible"] for f in flags], [False, True, True, False])
        for question in ("renewal", "second"):
            self.assertEqual([f[question] for f in flags], [False, False, True, False])
        scores = rows[2]["scores"]
        self.assertEqual([scores[k]["groups"] for k in ("pair", "single", "erase", "stale")], [48, 0, 16, 0])
        self.assertEqual(scores["keys"]["by_request"], [358, 0])
        self.assertEqual(scores["values"]["by_request"], [2, 384])
        self.assertEqual(rows[1]["effects"]["full"]["delta"], -4)
        rows[2]["agreement"]["stale"]["changed"] += 1
        self.assertFalse(check(rows[2], refs[2])["renewal"])
        scores["pair"]["by_request"][0] -= 1
        with self.assertRaises(ValueError):
            check(rows[2], refs[2])
