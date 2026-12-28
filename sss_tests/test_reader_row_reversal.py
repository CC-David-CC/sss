"""No checkpoints or private examples are needed for this diagnostic."""
from copy import deepcopy
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_compose import Request
from sss.suites.ascii_school.reader_substeps import panels
from tools.residual import reader_row_reversal as audit


def sample(folder, seed=7612, arm="fixed", step=159744):
    """Use three distinct marked groups and real control totals, with toy metadata."""
    folder.mkdir(exist_ok=False)
    steps = list(range(step-9216, step+1, 3072))
    design = dict(seed=seed, steps=steps, start=step-12288, parameters=30451712, mini=False,
                  arch="packet", panels=audit.PANEL_DIGEST, omitted=[1, 0],
                  parent=digest([seed, "prior"]), boundary=digest([seed, "model"]))
    if arm != "original":
        design["presentation"] = dict(arm=arm, seed=seed, end=step)
    rows = [dict(step=s, model=digest([s, seed, arm]), scores={}) for s in steps]
    for panel, (n, exact, strict) in audit.EXPECTED.items():
        classes = audit.reference()[panel]
        indices = {classes.index(i) for i in range(3)}
        control = dict(reversed=dict(exact=exact, strict=strict), solver=dict(strict=n),
                       blind=dict(strict=0), constant=dict(strict=0))
        cell = dict(groups=[int(i in indices) for i in range(n)], stages=[dict(strict=3)], controls=control)
        rows[-1]["scores"][panel] = dict(native=dict(cells=dict(omitted=cell)))
    meta = dict(design=design, sha256=digest([seed, arm, step, "archive"]))
    write(folder, rows, meta)
    report = dict(deepcopy(meta), archive=dict(sha256=meta["sha256"]), rows=deepcopy(rows))
    audit.aggregates(report["rows"][-1]["scores"], {})
    for table in report["rows"][-1]["scores"].values():
        table["native"]["cells"]["omitted"]["change"] = dict(retained=0, lost=0, gained=3)
    return report, rows, meta


def write(folder, rows, meta):
    for row in rows:
        data = gzip.compress(json.dumps(row).encode())
        (folder/f"step-{row['step']}.json.gz").write_bytes(data)
    manifest = dict(meta, row_digests=[digest(row) for row in rows])
    (folder/"run.json").write_text(json.dumps(manifest))


class ReversedRules(unittest.TestCase):
    def test_full_history_uses_sealed_logs_only(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            original, forks = root/"original", root/"forks"
            original.mkdir()
            forks.mkdir()
            retries = {"rows-7612-fixed-159744", "longer-7612-172032"}
            previous = {}
            for seed, end, arm in audit.records(196608):
                name = audit.stem(seed, arm, end)
                base = original if arm == "original" else forks
                folder = base/(name+"-retry1" if name in retries else name)
                report, rows, meta = sample(folder, seed, arm, end)
                key = seed, arm
                if key in previous:
                    parent, boundary = previous[key]
                    for obj in (report, meta):
                        obj["design"].update(parent=parent, boundary=boundary)
                    write(folder, rows, meta)
                    for values in report["rows"][-1]["scores"].values():
                        values["native"]["cells"]["omitted"]["change"] = dict(retained=3, lost=0, gained=0)
                previous[key] = report["sha256"], rows[-1]["model"]
                (root/(name+".json")).write_text(json.dumps(report))
            pins = audit.index(root, 196608)
            self.assertEqual(len(pins["entries"]), 36)
            results = audit.analyze(pins, original, forks)
            self.assertEqual(len(results), 108)
            self.assertEqual(sum(row["retained_distinct"] == 2 for row in results), 81)
            # Even identical bytes under an interrupted attempt's name are ineligible.
            for base, name in ((original, "longer-7612-172032"), (forks, "rows-7612-fixed-159744")):
                retry = base/(name+"-retry1")
                rejected = retry.rename(base/name)
                with self.assertRaises(ValueError):
                    audit.analyze(pins, original, forks)
                rejected.rename(retry)

    def test_reference_positions(self):
        bank = panels()
        self.assertEqual(digest(bank), audit.PANEL_DIGEST)
        for split, codes in audit.reference().items():
            self.assertEqual(len(bank[split])*12, len(codes))
            for position, value in enumerate(codes):
                table, key = divmod(position, 12)
                rows = bank[split][table][0]
                def same(i):
                    return Request(rows, i, (0, 1)).answer() == Request(rows, i, (1, 0)).answer()
                expected = 1+int(same((key+1) % 12)) if same(key) else 0
                self.assertEqual(value, expected)

    def test_disjoint_same_totals(self):
        same = audit.overlaps([2, 2, 0, 1], [1, 1, 0, 0])
        diff = audit.overlaps([2, 2, 0, 1], [0, 0, 1, 1])
        self.assertEqual(same["reader"], diff["reader"])
        self.assertEqual((same["shared"], diff["shared"]), (2, 0))
        self.assertEqual((diff["original_distinguishes"], diff["key_distinguishes"]), (1, 1))

    def test_zero_and_full(self):
        for labels in audit.reference().values():
            n = len(labels)
            for passed in (0, 1):
                x = audit.overlaps(labels, [passed]*n)
                self.assertEqual(sum(x[m] for m in ("neither", "reader_only", "shared", "reversed_only")), n)
                self.assertEqual(x["shared"], labels.count(2)*passed)

    def test_invalid(self):
        for labels, flags in [([], []), ([0, 1], [1]), ([0], [True]), ([1], [-1]), ([1], [2]), ([3], [1])]:
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                audit.overlaps(labels, flags)

    def test_retained_intersection(self):
        move = dict(retained=2, lost=1, gained=1)
        x = audit.comparison([0, 1, 2, 2], [1, 0, 1, 1], [1, 1, 1, 0], move)
        self.assertEqual((x["retained_shared"], x["retained_distinct"]), (1, 1))
        with self.assertRaises(ValueError):
            audit.comparison([0, 1, 2, 2], [1, 0, 1, 1], [1, 0, 1, 1], move)

    def test_wrong_count(self):
        with self.assertRaises(ValueError):
            audit.comparison([0, 1], [1, 1], None, dict(retained=0, gained=1, lost=0))


class LogIdentity(unittest.TestCase):
    def setUp(self):
        holder = TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.folder = Path(holder.name)/"input"
        self.report, self.rows, self.meta = sample(self.folder)
        self.entry = audit.bind(self.report, 7612, "fixed", 159744)

    def test_digest(self):
        flags = audit.flags_at(self.folder, self.entry)
        self.assertEqual([sum(v) for v in flags.values()], [3, 3, 3])

    def test_same_count_splice(self):
        cell = self.rows[-1]["scores"]["fresh"]["native"]["cells"]["omitted"]
        flags = cell["groups"]
        i, j = flags.index(1), flags.index(0)
        flags[i], flags[j] = 0, 1
        row = json.dumps(self.rows[-1]).encode()
        (self.folder/"step-159744.json.gz").write_bytes(gzip.compress(row))
        with self.assertRaisesRegex(ValueError, "Invalid reading"):
            audit.flags_at(self.folder, self.entry)

    def test_nonterminal_tamper(self):
        (self.folder/"step-150528.json.gz").write_bytes(gzip.compress(b'{"step":150528}'))
        with self.assertRaisesRegex(ValueError, "Invalid reading"):
            audit.flags_at(self.folder, self.entry)

    def test_wrong_model_with_consistent_new_digests(self):
        self.rows[-1]["model"] = "5"*64
        write(self.folder, self.rows, self.meta)
        with self.assertRaisesRegex(ValueError, "Different private"):
            audit.flags_at(self.folder, self.entry)

    def test_changed_panel_or_arm(self):
        for field, value in [("seed", 7613), ("panels", "0"*64), ("omitted", [0, 1]), ("start", 1)]:
            altered = deepcopy(self.report)
            altered["design"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                audit.bind(altered, 7612, "fixed", 159744)
        with self.assertRaises(ValueError):
            audit.bind(self.report, 7612, "varying", 159744)

    def test_wrong_control(self):
        node = self.report["rows"][-1]["scores"]["fresh"]["native"]["cells"]["omitted"]
        node["controls"]["reversed"]["strict"] -= 1
        with self.assertRaisesRegex(ValueError, "control"):
            audit.bind(self.report, 7612, "fixed", 159744)

    def test_symlink(self):
        step = self.folder/"step-159744.json.gz"
        target = step.rename(self.folder/"copy.gz")
        step.symlink_to(target)
        with self.assertRaises(ValueError):
            audit.flags_at(self.folder, self.entry)

    def test_complete_prefix(self):
        root = self.folder.parent
        for seed, end, arm in audit.records(159744):
            name = audit.stem(seed, arm, end)
            path = root/(name+"-retry1" if name == "rows-7612-fixed-159744" else name)
            report, _, _ = sample(path, seed, arm, end)
            (root/(name+".json")).write_text(json.dumps(report))
        pins = audit.index(root, 159744)
        out = audit.analyze(pins, root, root)
        self.assertEqual(len(out), 27)
        for row in out:
            self.assertEqual((row["reader"], row["shared"], row["reader_only"]), (3, 1, 2))
            self.assertIsNone(row["retained"])
            self.assertTrue(all(type(v) in (int, str) or v is None for v in row.values()))
        pins["entries"].pop()
        with self.assertRaises(ValueError):
            audit.analyze(pins, root, root)


if __name__ == "__main__":
    unittest.main()
