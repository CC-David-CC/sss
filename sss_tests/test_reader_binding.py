from copy import deepcopy
import unittest

from tools.residual.reader_binding import doses, gains


class BindingAudit(unittest.TestCase):
    def test_displacements(self):
        sham = dict(relative=[0., 0.], l1=[0., 0.], flips=[0, 0])
        donor = dict(sham, relative=[2., 2.], flips=[44, 44])
        doses(dict(sham=sham, values=donor))
        for v in (dict(l1=[1., 0.]), dict(relative=[-1., 0.]), dict(relative=[1., float("inf")])):
            with self.assertRaises(ValueError):
                doses(dict(sham=sham, values=donor | v))
        with self.assertRaises(ValueError):
            doses(dict(sham=donor, values=donor))

    def test_carriers_and_eligibility(self):
        expected = dict(inherit=48, retain=0)
        other = dict(inherit=0, retain=48)
        typical = dict(weights=expected, values=other)
        swapped = dict(weights=other, values=expected)
        edits = dict(key=typical, relation=typical, needed=swapped,
                     order=dict(values=other, aligned=expected, offset=other))
        effects = {k: dict(delta=48, low=48, high=48)
                   for k in ("key", "relation", "needed", "aligned_minus_values", "aligned_minus_offset")}
        report = dict(edits=edits, contrast=effects, free=dict(groups=44), controls=dict(blind=dict(groups=0)))
        self.assertEqual(gains(report), dict(eligible=True, separate=True, alignment=True))
        low = deepcopy(report)
        low["contrast"]["needed"]["low"] = 0
        self.assertEqual(gains(low), dict(eligible=True, separate=False, alignment=True))
        for change in (dict(free=dict(groups=43)), dict(controls=dict(blind=dict(groups=3)))):
            self.assertEqual(gains(report | change), dict(eligible=False, separate=False, alignment=False))
        with self.assertRaises(ValueError):
            gains(report | dict(edits=edits | dict(needed=typical)))

    def test_six_verified_replays(self):
        import json
        from tools.residual.reader_binding import ROOT, check, references
        from sss.records import file_sha256

        path = ROOT/"binding.json"
        self.assertEqual(file_sha256(path), "4664e343e5a6a13677e0c8ed8176f2dcda972e315cefbfbd3252781df596598e")
        rows = json.loads(path.read_bytes())
        parents = references()
        status = [check(r, ref) for r, ref in zip(rows, parents, strict=True)]
        self.assertEqual([i for i, s in enumerate(status) if s["eligible"]], [2, 4])
        self.assertFalse(any(s["separate"] for s in status))
        self.assertEqual([i for i, s in enumerate(status) if s["alignment"]], [2])
        order = rows[2]["edits"]["order"]
        self.assertEqual([order[k]["retain"] for k in ("values", "aligned", "offset")], [16, 48, 7])
        for k in ("key", "relation"):
            self.assertEqual(rows[2]["edits"][k]["weights"]["inherit"], 0)
        with self.assertRaises(ValueError):
            check(rows[2], parents[4])
        changed = deepcopy(rows[2])
        changed["edits"]["key"]["both"]["flips"][0] -= 1
        with self.assertRaises(ValueError):
            check(changed, parents[2])
