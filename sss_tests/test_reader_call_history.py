"""Test the four-checkpoint supplement on synthetic group histories only."""

from contextlib import redirect_stdout
from csv import DictReader
import gzip
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sss.records import digest
from tools.residual import reader_call_history as history


def case(seed, arch, step, prev, private, root):
    """The sixteen possible histories repeat in order. No model or example text."""
    k = history.STEPS.index(step)
    design = dict(arch=arch, seed=seed, start=step-12288, schedule="interleaved", mini=False,
                  steps=list(range(step-9216, step+1, 3072)), omitted=[1, 0], parameters=30451712,
                  panels="same", initial="base", fields="fields", composition="compose",
                  practice="practice", torch="version", device="cuda", recompute=[1, 2, 3, 5])
    if prev:
        design.update(parent=prev["sha256"], boundary=prev["rows"][-1]["model"])
    scores = {}
    for panel, family, method in history.SLICES:
        panel_data = scores.setdefault(panel, {"native": {"cells": {}}, "reuse": {}})
        if method == "native":
            table = panel_data["native"]["cells"]
        else:
            table = panel_data["reuse"].setdefault(method[:2], {"free": {}})["free"]
        n = 576 if family == "omitted" else 1728
        table[family] = {"groups": [(j >> (3-k)) & 1 for j in range(n)]}
    row = {"model": digest([arch, seed, step]), "step": step, "scores": scores}
    data = dict(design=design, sha256=digest(row), row_digests=["unread"]*3 + [digest(row)])
    private.mkdir()
    (private/"run.json").write_text(json.dumps(data))
    (private/f"step-{step}.json.gz").write_bytes(gzip.compress(json.dumps(row).encode()))
    for panel, family, method in history.SLICES:
        part = history.cell(row, panel, family, method)
        n = len(part.pop("groups"))
        part.update(membership=dict(strict=n//2, n=n), change=dict(retained=n//4, gained=n//4, lost=n//4))
    public = dict(design=design, sha256=data["sha256"], rows=[row])
    (root/f"compare-{seed}-{arch}-interleaved-{step}.json").write_text(json.dumps(public))
    return public


def reader(root, seed=7612, arch="packet"):
    previous, names = None, []
    for step in history.STEPS:
        path = root/f"{seed}-{arch}-{step}"
        previous = case(seed, arch, step, previous, path, root)
        names.append(path)
    return names


class Histories(unittest.TestCase):
    def test_bins_and_intersections(self):
        for k in range(16):
            flags = [[int(bit)] for bit in f"{k:04b}"]
            counts = history.histogram(flags, 1)
            self.assertEqual(counts[k], 1)
            self.assertEqual(sum(counts), 1)
            r = history.summarize(counts, 1)
            self.assertEqual(r["all_three"], int(k in (7, 15)))
            self.assertEqual(r["new_through_middle"], int(k in (6, 7)))
            self.assertEqual(r["new_through_end"], int(k == 7))
            self.assertEqual(r["lost_then_back"], int(k in (5, 13)))
            self.assertEqual(r["all_four"], int(k == 15))

    def test_matching_marginals_can_hide_different_groups(self):
        # Middle is perfect in both cases. The two adjacent overlaps are one.
        a = history.histogram([[0, 0], [1, 0], [1, 1], [1, 0]], 2)
        b = history.histogram([[0, 0], [1, 0], [1, 1], [0, 1]], 2)
        left, right = [history.summarize(h, 2) for h in (a, b)]
        for name in ("first_kept", "last_kept", "anchor", "middle", "end"):
            self.assertEqual(left[name], right[name])
        self.assertEqual((left["all_three"], right["all_three"]), (1, 0))

    def test_invalid_groups_and_marginals(self):
        for col in ([1, 2], [True, 0], [1], [1, 0, 0]):
            with self.assertRaises(ValueError):
                history.histogram([[1, 1]]*3+[col], 2)
        for bins in ([1]*15, [1]*15+[-1], [1]*15+[0], [1]*15+[True]):
            with self.assertRaises(ValueError):
                history.summarize(bins, 16)
        cells = [{"membership": {"strict": 8, "n": 16}, "change": {"retained": value}}
                 for value in (4, 4, 4, 3)]
        with self.assertRaisesRegex(ValueError, "adjacent"):
            history.check_counts([1]*16, cells, 16)
        cells[0]["membership"]["strict"] = 7
        with self.assertRaisesRegex(ValueError, "marginal"):
            history.check_counts([1]*16, cells, 16)

    def test_private_identity_and_integrity(self):
        with TemporaryDirectory() as tmp:
            files = reader(Path(tmp))
            obj = history.extract(files)
            self.assertEqual(set(obj), {"seed", "arch", "checkpoints", "counts"})
            self.assertEqual(obj["counts"][0], [36]*16)
            self.assertNotIn("groups", json.dumps(obj))
            with self.assertRaises(ValueError):
                history.extract(files[::-1])
            f = files[2]/"run.json"
            valid = json.loads(f.read_bytes())
            for key in ("seed", "parent", "boundary", "panels", "initial", "composition", "torch"):
                changed = json.loads(json.dumps(valid))
                changed["design"][key] = "wrong"
                f.write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    history.extract(files)
            valid["row_digests"][-1] = "wrong"
            f.write_text(json.dumps(valid))
            with self.assertRaisesRegex(ValueError, "probe"):
                history.extract(files)

    def test_cli_checks_all_readers(self):
        def run(*args):
            out = StringIO()
            with patch.object(sys, "argv", ["history", *map(str, args)]), redirect_stdout(out):
                history.main()
            return out.getvalue()

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            counts = []
            for seed, arch in history.READERS:
                f = root/f"{seed}-{arch}.json"
                f.write_text(run("--extract", *reader(root, seed, arch)))
                counts.append(f)
            with patch("tools.residual.reader_substeps_fields.ROOT", root):
                text = run("--join", *counts)
                records = list(DictReader(StringIO(text)))
                self.assertEqual(len(records), 72)
                self.assertEqual(records[0]["new_through_end"], "36")
                table = root/"table.csv"
                table.write_text(text)
                self.assertIn("72", run("--check", table))
                table.write_text(text.replace("26_free", "30_free", 1))
                with self.assertRaises(ValueError):
                    run("--check", table)
                with self.assertRaises(ValueError):
                    run("--join", *counts[::-1])
                data = json.loads(counts[0].read_bytes())
                data["checkpoints"][-1] = "f"*64
                counts[0].write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError, "report"):
                    run("--join", *counts)
