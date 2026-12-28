"""Independent small receipts for fifteen conditions. No model loading."""

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from sss.records import digest
from sss.suites.ascii_school.learned.ledger import put
from tools.residual.learned.position_live_report import (
    BUNDLES, PARENT, STEPS, binding, marker, private, validate,
)


def scenario(root):
    tape, reader, orders = digest("tape"), digest("reader"), {}
    base = dict(supplied=dict(orders=orders, requests=13824, lookups=27648, differences=0),
                checkpoints={str(s): {} for s in STEPS}, lookups=15*27648)
    offline = dict(reader=reader, policies={str(s): digest(s) for s in STEPS}, panels=dict(validation=base))
    native = {str(t): dict(ids=digest("ids"), decisions=digest(["native", t])) for t in STEPS}
    dirs = []
    for name in BUNDLES:
        cfg = marker(name, tape, offline["policies"])
        cfg["reader"] = reader
        job = binding(cfg)
        path = root/digest(job)
        path.mkdir()
        dirs.append(path)
        rows = []
        for mode, step in cfg["schedule"]:
            same = mode == "supplied" or mode == "both" and step == 12288
            if step:
                base["checkpoints"][str(step)][mode] = dict(orders=orders, requests=13824, lookups=27648,
                                                           differences=0 if same else 9)
            calls = dict(calls=27648, elapsed_s=3., execution_s=2.)
            label = ["supplied", 0] if same else [mode, step]
            rows.append(dict(setting=mode, step=step, lookups=27648, calls=27648, scores=orders,
                             online=dict(calls, method="online"), cached=dict(calls, method="offline_join"),
                             decisions=digest(label), groups=digest(["groups", label]), ids=digest("ids")))
        payload = dict(source=digest("code"), reader=reader, config=cfg, pairs=rows,
                       census=dict(calls=4608, pin=tape, elapsed_s=1.), calls=142848, lookups=138240,
                       setup_s=2., evaluation_s=33., peak_B=1, reserved_B=2)
        pin = put(path/"private.json", payload)
        put(path/"complete.json", dict(run_id=path.name, identity=job, code=digest("code"),
                                      status="COMPLETE", step=49152, save=PARENT,
                                      summary=dict(file="private.json", sha256=pin)))
    reports = [private(f, offline, native) for f in dirs]
    return reports, offline, native, dirs


class OnDevice(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.reports, self.offline, self.native, self.paths = scenario(Path(tmp.name).resolve())

    def test_all_calls(self):
        pairs = validate(self.reports, self.offline, self.native)
        self.assertEqual(len(pairs), 15)
        self.assertEqual(sum(r["calls"] for r in pairs)+3*4608, 428544)
        self.assertEqual(len({(p["setting"], p["step"]) for p in pairs}), 15)
        self.assertNotIn(str(self.paths[0]), json.dumps(self.reports))

    def test_edited_summary(self):
        path = self.paths[0]
        with (path/"private.json").open("ab") as handle:
            handle.write(b" ")
        with self.assertRaises(ValueError):
            private(path, self.offline, self.native)

    def test_missing_or_foreign_device(self):
        with self.assertRaises(ValueError):
            validate(self.reports[1:], self.offline, self.native)
        for bad in (dict(code=digest("build")), dict(tape=digest("other")), dict(reserved_B=0),
                    dict(owner="unrequested"), dict(evaluation_s=4.)):
            records = deepcopy(self.reports)
            records[1].update(bad)
            with self.assertRaises(ValueError):
                validate(records, self.offline, self.native)

    def test_different_scores_or_proof(self):
        for bad in (dict(calls=0), dict(step=1), dict(orders={"BA": 1}), dict(decisions=digest("changed")),
                    dict(secret="no"), dict(online=dict(execution_s=3, elapsed_s=1))):
            records = deepcopy(self.reports)
            records[0]["pairs"][0].update(bad)
            with self.assertRaises(ValueError):
                validate(records, self.offline, self.native)
        records = deepcopy(self.reports)
        records[0]["pairs"][-1]["groups"] = digest("drift")
        with self.assertRaises(ValueError):
            validate(records, self.offline, self.native)
