from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from sss.suites.ascii_school.reader_averaging_study import (
    METHODS, PARENTS, PARENT_STEP, READINGS, SCHEMA, SEEDS, learning_rate,
)
from tools.residual.reader_averaging_study import (
    COUNTS, ROOT, TYPES, compare, endpoint, expected, new_retained, origins, render, report, validate,
)


def change(before, after, n):
    common = min(before, after)
    return dict(kept=common, lost=before-common, gained=after-common, neither=n-max(before, after))


def fixture(seed, method):
    """Use real published parent totals and synthetic child measurements."""
    design, enrollment, panels, rename = expected(seed)
    checkpoint, model, _ = PARENTS[seed]
    cfg = dict(schema=SCHEMA, method=method, seed=seed, mini=False, readings=list(READINGS),
               parent=checkpoint, parent_model=model, parent_design=design, start=PARENT_STEP,
               panels=panels, rename=rename, enrollment=deepcopy(enrollment), torch="2.7.1+cu118",
               device="NVIDIA GeForce RTX 3070", cuda="11.8")
    nopt = 3 if method == "mean_delta" else 1

    def pins(i):
        return dict(model=model if not i else f"{i:064x}", rng="c"*64, histories=["d"*64]*nopt)

    result = dict(design=cfg, parameters=30451712, agreement=1.e-9, split=pins(10), setup_s=2.,
                  proof_s=3., resumes=[], rows=[], seals=[], max_rss_KiB=400000, last_invocation_s=120.)
    for i, offset in enumerate(READINGS):
        row = dict(offset=offset, step=offset+PARENT_STEP, train_s=i*20., eval_s=i+1.,
                   pins=pins(i), metrics={}, peak_allocated_B=700000, peak_reserved_B=900000)
        for panel, tables in COUNTS.items():
            for name, per in TYPES.items():
                n, key = tables*per, panel+"/"+name
                count = i*nopt
                data = dict(n=n, symbol_nll=1.5, count=dict(exact=count, strict=count,
                                                           order=count, key=count))
                if name in ("familiar", "omitted"):
                    data["count"]["renamed"] = count
                if not i:
                    exact, strict = origins(seed)[key]
                    data["source"] = dict(exact=exact, strict=strict, transition=change(strict, 0, n))
                else:
                    data["transition"] = {k: change(count-nopt, count, n) for k in data["count"]}
                row["metrics"][key] = data
        if i:
            row.update(first_lr=learning_rate(READINGS[i-1]), last_lr=learning_rate(offset-1),
                       answer_loss=1., gradient_norm=[1., 0.5, 2.], clipped=[0, 0, 123])
            result["seals"].append(dict(offset=offset, model=pins(i)["model"], sha256="f"*64,
                                        bytes=30451712*4*(1+2*nopt)+2, save_s=0.25))
        result["rows"].append(row)
    return result


class Evidence(unittest.TestCase):
    def test_registered_pairs_and_partial(self):
        records = [fixture(s, m) for s in SEEDS for m in METHODS]
        cells = compare(records)
        self.assertEqual(endpoint(records[0], "omitted"), 3)
        self.assertIn("|7612|3|9|+6|", report(cells))
        self.assertIn("|7612|3|Pending|Pending|", report(compare(records[:1])))
        width = None
        for line in report(cells).splitlines():
            if line.startswith("|"):
                width = width or line.count("|")
                self.assertEqual(width, line.count("|"))
            else:
                width = None
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            compare(records[:1]*2)
        records[1]["rows"][0]["pins"]["rng"] = "e"*64
        with self.assertRaisesRegex(ValueError, "Unmatched"):
            compare(records[:2])

    def test_refuse_incompatible_counts_private_records_and_unsealed_data(self):
        good = fixture(7613, "mean_delta")
        for corrupt in (
            lambda r: r["design"].update(parent="a"*64),
            lambda r: r["design"].update(rename="b"*64),
            lambda r: r["design"].update(mini=True),
            lambda r: r["design"]["enrollment"].update(order="b"*64),
            lambda r: r["design"].update(device="unknown"),
            lambda r: r.update(flags={}),
            lambda r: r.update(agreement=1.e-4),
            lambda r: r["rows"].pop(),
            lambda r: r["rows"][-1].update(last_lr=1.),
            lambda r: r["rows"][3].update(train_s=0),
            lambda r: r["rows"][1]["pins"]["histories"].pop(),
            lambda r: r["rows"][0]["pins"]["histories"].__setitem__(0, "f"*64),
            lambda r: r["rows"][1]["metrics"]["validation/26"].update(symbol_nll=float("nan")),
            lambda r: r["rows"][1]["metrics"]["fresh/omitted"]["transition"]["strict"].update(lost=10),
            lambda r: r["rows"][0]["metrics"]["fresh/26"]["source"].update(exact=0),
            lambda r: r["rows"][-1]["metrics"]["practice/29"]["count"].update(key=0),
            lambda r: r["resumes"].append(dict(offset=0, setup_s=1.)),
            lambda r: r["seals"].pop(),
            lambda r: r["seals"][0].update(model="d"*64),
            lambda r: r["seals"][2].update(bytes=5),
        ):
            damaged = deepcopy(good)
            corrupt(damaged)
            with self.subTest(corruption=corrupt.__code__.co_firstlineno), self.assertRaises(ValueError):
                validate(damaged)
        self.assertEqual(validate(good), (7613, "mean_delta"))

    def test_new_learning_bounds(self):
        one = fixture(7612, "mean_gradient")
        self.assertEqual(new_retained(one, "omitted"), (3, 3))
        self.assertIn("|BA|576|0|3|3|80.00|0.0375|", report(compare([one])))
        # Overlap with the starting successes cannot be inferred from marginals.
        entry = one["rows"][0]["metrics"]["fresh/omitted"]["count"]
        for before, bounds in ((1, (2, 3)), (3, (0, 3)), (575, (0, 1)), (576, (0, 0))):
            entry["strict"] = before
            self.assertEqual(new_retained(one, "omitted"), bounds)

    def test_field_changes_and_new_alphabet(self):
        one = fixture(7612, "mean_gradient")
        rows = one["rows"]
        # Rename accuracy is independent of the six required probes.
        last = rows[-1]["metrics"]["fresh/omitted"]
        last["count"]["renamed"] = 1
        last["transition"]["renamed"] = change(3, 1, 576)
        text = report(compare([one]))
        self.assertIn("|7612|mean_gradient|0|0 / 0|0 / 0|0 / 0|—|—|", text)
        self.assertIn("|7612|mean_gradient|576|1 / 1|1 / 1|1 / 1|1|0|", text)
        self.assertIn("|7612|mean_gradient|BA|576|4|4|4|1|4|", text)

    def test_chart_values(self):
        from tools.residual.reader_averaging_chart import progress

        cells = compare([fixture(seed, method) for seed in SEEDS for method in METHODS])
        diagram = ET.fromstring(progress(cells))
        labels = [e.text for e in diagram.iter() if e.tag.endswith("}title")]
        self.assertFalse(any(e.text == "Pending" for e in diagram.iter()))
        self.assertEqual(len(labels), 1+6+2+3*len(cells)*len(READINGS))
        for (seed, method), record in cells.items():
            title = "Mean gradient" if method == "mean_gradient" else "Mean update"
            for row in record["rows"]:
                prefix = f'{seed} {title} at {row["offset"]:,} updates, '
                for panel, denom in (("practice/familiar", 2304), ("fresh/familiar", 1728),
                                     ("fresh/omitted", 576)):
                    expected = row["metrics"][panel]["count"]["exact"]
                    self.assertIn(prefix+f"{expected:,}/{denom:,}", labels)

    def test_write_once_round_trip(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            with self.assertRaisesRegex(ValueError, "No results"):
                render(folder, False)
            run = folder/"7614-mean_delta.json"
            run.write_text(json.dumps(fixture(7614, "mean_delta")))
            render(folder, False)
            render(folder)
            with self.assertRaises(FileExistsError):
                render(folder, False)
            plot = folder/"progress.svg"
            graph = plot.read_text()
            self.assertIn("Pending", graph)
            plot.write_text(graph.replace("Pending", "0"))
            with self.assertRaisesRegex(ValueError, "progress.svg"):
                render(folder)
            plot.write_text(graph)
            (folder/"README.md").write_text("broken")
            with self.assertRaisesRegex(ValueError, "disagrees"):
                render(folder)
            run.rename(folder/"wrong.json")
            with self.assertRaisesRegex(ValueError, "identity"):
                render(folder, False)

    def test_real_reports_when_available(self):
        for child in ROOT.glob("averaging-rtx-*"):
            render(child)
