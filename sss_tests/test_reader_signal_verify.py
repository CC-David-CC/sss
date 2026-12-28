"""Exercise a synthetic complete five-fork report and reject corrupted controls."""

from copy import deepcopy
import unittest

from sss.suites.ascii_school.reader_signal import NATIVE, OFFSETS, OVERLAPS, SIGNALS, UPDATE, contrasts
from sss_tests.test_reader_switch_early import fixture
from tools.residual.reader_signal import FAMILIAR, N, PINS, check, check_native


def example():
    baseline = fixture()[0]["rows"][:len(OFFSETS)]
    native = {k: N for k in NATIVE}
    native["order_flips"] = 0
    rows = deepcopy(baseline)
    for r in rows:
        r["rng"] = ["a"*64, "b"*64]
        r["native"] = {s: {p: native.copy() for p in FAMILIAR} for s in r["scores"]}
    event = dict.fromkeys(UPDATE, 0.)
    event.update(norm=2., scale=1./(2.+1.e-6))
    overlap = dict.fromkeys(OVERLAPS, 0.)
    arm = dict(rows=rows, updates=[event.copy() for _ in range(128)], restore_s=1.)
    pins = dict(seed=7612, prefix="test")
    report = dict(**pins, early=PINS[7612], arms={s: deepcopy(arm) for s in SIGNALS},
                  pairs=[dict(**q, kept=N, lost=0, gained=0) for q in contrasts()],
                  timing=dict(setup=1., load=1., split=1., verify=1.), elapsed=200., peak=1)
    return report, pins, baseline, [overlap]*128


class Verify(unittest.TestCase):
    def test_complete(self):
        params = example()
        self.assertIs(check(*params), params[0])

    def test_bad_updates_and_readings(self):
        for defect in ("norm", "scale", "first_overlap", "helper", "negative", "reference", "rng",
                       "score", "start", "native", "extra", "omitted", "steps", "caps", "timing",
                       "pair", "missing", "cross", "arm", "prefix"):
            report, *expected = example()
            arms = report["arms"]
            arm = arms["shift"]
            first = arm["updates"][0]
            if defect in first:
                first[defect] += 0.125
            elif defect == "negative":
                arm["updates"][-1]["answer"] = -1
            elif defect == "reference":
                arms["both"]["rows"][2]["model"] = "a"*64
            elif defect == "rng":
                arm["rows"][3]["rng"].reverse()
            elif defect == "score":
                arms["both"]["rows"][2]["scores"]["fresh"]["operations"]["A"]["self"]["row"] = 0
            elif defect == "start":
                arm["rows"][0]["native"]["fresh"]["AA"]["trace_first"] -= 1
            elif defect == "native":
                arm["rows"][1]["native"]["fresh"]["AA"]["order_flips"] += 1
            elif defect == "extra":
                arm["rows"][-1]["native"]["validation"]["BA"] = {}
            elif defect == "omitted":
                arm["updates"].pop()
            elif defect == "steps":
                arm["rows"][1]["step"] += 1
            elif defect == "caps":
                report["elapsed"] = 901.
            elif defect == "timing":
                report["elapsed"] = 1.
            elif defect == "pair":
                report["pairs"][-1]["kept"] -= 1
            elif defect == "missing":
                report["pairs"].pop()
            elif defect == "cross":
                report["pairs"].reverse()
            elif defect == "arm":
                del arms["answer"]
            else:
                report["prefix"] = "wrong"
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                check(report, *expected)

    def test_native_intersections(self):
        r = example()[0]["arms"]["both"]["rows"][0]["native"]["validation"]["BB"]
        for k in ("joint", "key_both", "key_flips", "three", "stop", "symbol"):
            with self.assertRaises(ValueError):
                check_native(dict(r, **{k: r[k]-1}))
