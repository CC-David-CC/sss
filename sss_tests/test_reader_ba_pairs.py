import unittest

from sss.records import file_sha256
from tools.residual.reader_ba_chart import render as chart
from tools.residual.reader_ba_diagnostic import ROOT, anchors, render as csv
from tools.residual.reader_ba_long import controls_pass, load


class PairedContinuation(unittest.TestCase):
    def test_first_three_architecture_pairs(self):
        path = ROOT/"ba12288-6.jsonl"
        self.assertEqual(file_sha256(path), "8ec779245082ac8d5b7637e950ca4fb998794fc6d8224b9babf8bac804b95dd2")
        parent, retained = anchors()
        runs = load(path)
        self.assertEqual(chart(parent, runs), path.with_suffix(".svg").read_text())
        self.assertEqual(csv(runs, retained), path.with_suffix(".csv").read_bytes())
        self.assertEqual(len(runs), 6)
        self.assertTrue(all(map(controls_pass, runs)))
        for r in runs:
            self.assertEqual(sum(r["retention"]), 0)
            for row in r["rows"]:
                for panel in row["scores"].values():
                    for part in panel["cells"].values():
                        self.assertEqual(part["stages"][-1]["strict"], 0)
        v = [r["rows"][-1]["scores"]["validation"]["cells"] for r in runs]
        self.assertEqual([c["familiar"]["stages"][-1]["exact"] for c in v], [149, 159, 150, 167, 161, 206])
        self.assertEqual([c["omitted"]["stages"][-1]["exact"] for c in v], [46, 49, 49, 48, 48, 39])
        self.assertTrue(all(c["omitted"]["dependency"]["native"]["both"]["n"] == 0 for c in v))

    def test_next_three_architecture_pairs(self):
        from hashlib import sha256
        from tools.residual.reader_ba_diagnostic import describe

        prefix = ROOT/"ba12288-6.jsonl"
        path = ROOT/"ba12288-rotation4.jsonl"
        combined = prefix.read_bytes()+path.read_bytes()
        self.assertEqual(sha256(combined).hexdigest(), "41d8cca7e012ab763e222aad4e638090712525bbefc05c88e43038f45d956b78")
        parent, retained = anchors()
        runs = load(path)
        self.assertEqual(chart(parent, load(prefix)+runs), path.with_suffix(".svg").read_text())
        self.assertEqual(csv(runs, retained), path.with_suffix(".csv").read_bytes())
        self.assertEqual(len(runs), 6)
        self.assertTrue(all(map(controls_pass, runs)))
        lines = (ROOT/"BA12288-4.md").read_text().splitlines()
        successes = []
        for r in runs:
            d = r["design"]
            arch, signal = d["cell"].split("_")
            self.assertEqual(sum(r["retention"]), 0)
            for row in r["rows"]:
                for split, panel in row["scores"].items():
                    for group, part in panel["cells"].items():
                        count = part["stages"][-1]["strict"]
                        if count:
                            successes.append((d["cell"], row["step"], split, group, count))
            final = r["rows"][-1]["scores"]
            counts = [str(final[s]["cells"][k]["stages"][-1]["exact"])
                      for s in ("practice", "validation") for k in ("familiar", "omitted")]
            name = str(d["seed"])
            self.assertIn("|"+"|".join([name+" "+signal.title(), arch.title(), *counts])+"|", lines)
            x = describe(final["validation"]["cells"]["omitted"])
            self.assertEqual(x["stop"], 576)
            locations = ["/".join(str(x[a+"_"+b]) for b in ("first", "second", "both", "exact_both"))
                         for a in ("native", "trace")]
            edits = ["/".join(str(x[a+"_"+b]) for b in ("both", "flips")) for a in ("key", "order")]
            self.assertIn("|"+"|".join([name, arch.title(), *locations, *edits])+"|", lines)
        self.assertEqual(successes, [("packet_trace", 2592, "practice", "familiar", 1)])
        self.assertEqual(runs[0]["rows"][2]["scores"]["practice"]["cells"]["familiar"]["change"]["lost"], 1)
        self.assertEqual(runs[4]["design"]["cell"], "sequence_both")
        for row in runs[4]["rows"]:
            s = row["scores"]["validation"]["cells"]["omitted"]["stages"]
            values = [s[1]["native"][0], s[1]["helper"][0], s[2]["native"][1], s[2]["helper"][1],
                      s[2]["native"][0], s[-1]["exact"]]
            self.assertIn(f"|{row['step']:,}|"+"|".join(map(str, values))+"|", lines)
        self.assertEqual(s[-1]["native"][1], 40)

    def test_rotations_five_and_six(self):
        from hashlib import sha256
        from tools.residual.reader_ba_diagnostic import describe

        paths = [ROOT/f"ba12288-{p}.jsonl" for p in ("6", "rotation4", "rotation6")]
        combined = b"".join(p.read_bytes() for p in paths)
        self.assertEqual(sha256(combined).hexdigest(), "89ada1a18f0e42b22d67bdc2ae1a9510c7d7844346c34d56c5eea03d4c6ed5fe")
        parent, retained = anchors()
        all_runs = [r for path in paths for r in load(path)]
        batch = all_runs[-6:]
        self.assertEqual(chart(parent, all_runs), paths[-1].with_suffix(".svg").read_text())
        self.assertEqual(csv(batch, retained), paths[-1].with_suffix(".csv").read_bytes())
        self.assertTrue(all(map(controls_pass, all_runs)))
        lines = (ROOT/"BA12288-6.md").read_text().splitlines()
        successes = []
        for r in batch:
            seed = str(r["design"]["seed"])
            arch, signal = r["design"]["cell"].title().split("_")
            self.assertEqual(sum(r["retention"]), 0)
            for row in r["rows"]:
                for split, panel in row["scores"].items():
                    for group, part in panel["cells"].items():
                        count = part["stages"][-1]["strict"]
                        if count:
                            successes.append((seed, arch, row["step"], split, group, count, part["change"]))
            final = r["rows"][-1]["scores"]
            counts = [str(final[s]["cells"][k]["stages"][-1]["exact"])
                      for s in ("practice", "validation") for k in ("familiar", "omitted")]
            symbols = describe(final["validation"]["cells"]["familiar"])["symbols"]
            self.assertIn("|"+"|".join([seed+" "+signal, arch, *counts, str(symbols)])+"|", lines)
            for label, k in (("Familiar", "familiar"), ("BA", "omitted")):
                x = describe(final["validation"]["cells"][k])
                self.assertEqual(x["stop"], x["n"])
                loc = ["/".join(str(x[a+"_"+b]) for b in ("first", "second", "both", "exact_both"))
                       for a in ("native", "trace")]
                edits = ["/".join(str(x[a+"_"+b]) for b in ("both", "flips")) for a in ("key", "order")]
                self.assertIn("|"+"|".join([label, seed, arch, *loc, *edits])+"|", lines)
        self.assertEqual(successes, [("7614", "Packet", 12288, "validation", "familiar", 1,
                                      dict(retained=0, gained=1, lost=0))])
        for r, expected in zip(batch[:2], ([1]*7+[2, 1], [1]*9), strict=True):
            for group in ("familiar", "omitted"):
                self.assertEqual([describe(t["scores"]["validation"]["cells"][group])["symbols"]
                                  for t in r["rows"]], expected)

    def test_complete_12288(self):
        from hashlib import sha256
        from tools.residual.reader_ba_long import audit_block

        paths = [ROOT/f"ba12288-{p}.jsonl" for p in ("6", "rotation4", "rotation6", "rotation8")]
        runs = [r for p in paths for r in load(p)]
        combined = b"".join(p.read_bytes() for p in paths)
        digest = sha256(combined).hexdigest()
        self.assertEqual(digest, "d0a56ab3aae9fbfc400a4fe686eefd8d6117c4cc01ebd8c183c7bf413744f66d")
        parent, retained = anchors()
        results = audit_block(parent, runs, 2304)
        self.assertEqual(len(results), 6)
        for effect in results.values():
            self.assertEqual(effect, dict(delta=[0, 0, 0], low=0, high=0))
        self.assertTrue(all(map(controls_pass, runs)))
        self.assertEqual(chart(parent, runs), paths[-1].with_suffix(".svg").read_text())
        self.assertEqual(csv(runs[-6:], retained), paths[-1].with_suffix(".csv").read_bytes())
        diagnostic = csv(runs, retained)
        self.assertEqual(len(diagnostic.splitlines()), 865)
        self.assertEqual(sha256(diagnostic).hexdigest(),
                         "c6eb2e80da7662f0a27b84721f7431c2e5aa31a2a5704269cad226f00cffece5")
        self.check_complete_report(runs, 12288, digest, [
            (7612, "packet_trace", 2592, "practice", "familiar"),
            (7614, "packet_answer", 12288, "validation", "familiar"),
        ])

    def check_complete_report(self, runs, step, digest, successes):
        from tools.residual.reader_ba_diagnostic import describe

        lines = (ROOT/f"BA{step}-8.md").read_text().splitlines()
        self.assertIn(f"`{digest}`.", lines)
        strata = [(s, k) for s in ("practice", "validation") for k in ("familiar", "omitted")]
        for arch in ("packet", "sequence"):
            readers = [r for r in runs if r["design"]["cell"].startswith(arch+"_")]
            for signal in ("answer", "trace", "both", "shift"):
                triple = sorted((r for r in readers if r["design"]["cell"] == arch+"_"+signal),
                                key=lambda r: r["design"]["seed"])
                self.assertEqual([r["design"]["seed"] for r in triple], [7612, 7613, 7614])
                scores = [r["rows"][-1]["scores"] for r in triple]
                counts = ["/".join(str(v[s]["cells"][k]["stages"][-1]["exact"]) for v in scores)
                          for s, k in strata]
                self.assertIn("|"+"|".join([arch.title(), signal.title(), *counts])+"|", lines)
            for total in (sum(r["elapsed"] for r in readers), sum(r["rows"][-1]["train_s"] for r in readers)):
                self.assertIn(f"{total:,.2f}", " ".join(lines))
        nonzero = []
        for r in runs:
            d = r["design"]
            for row in r["rows"]:
                for s, k in strata:
                    cell = row["scores"][s]["cells"][k]
                    if cell["stages"][-1]["strict"]:
                        nonzero.append((d["seed"], d["cell"], row["step"], s, k))
                    if row["step"] == step:
                        self.assertEqual(cell["change"]["retained"], 0)
        self.assertEqual(nonzero, successes)
        for r in runs[-6:]:
            seed = str(r["design"]["seed"])
            arch = r["design"]["cell"].split("_")[0].title()
            last = r["rows"][-1]
            self.assertTrue(any(line.startswith(f"|{seed}|{arch}|{last['train_s']:.2f}|{r['elapsed']:.2f}|")
                                for line in lines))
            for label, group in (("Familiar", "familiar"), ("BA", "omitted")):
                x = describe(last["scores"]["validation"]["cells"][group])
                loc = ["/".join(str(x[a+"_"+b]) for b in ("first", "second", "both", "exact_both"))
                       for a in ("native", "trace")]
                edits = ["/".join(str(x[a+"_"+b]) for b in ("both", "flips")) for a in ("key", "order")]
                self.assertIn("|"+"|".join([label, seed, arch, *loc, *edits])+"|", lines)

    def test_first_six_24576(self):
        from xml.etree import ElementTree

        from tools.residual.reader_ba_diagnostic import describe
        from tools.residual.reader_ba_first import measure

        earlier = [r for suffix in ("6", "rotation4", "rotation6", "rotation8")
                   for r in load(ROOT/f"ba12288-{suffix}.jsonl")]
        path = ROOT/"ba24576-rotation2.jsonl"
        self.assertEqual(file_sha256(path), "04bcffaef43975d55bff721114c172353e7077eb7f6b6df62075bbec29658fda")
        runs = load(path)
        parent, retained = anchors()
        with self.assertRaisesRegex(ValueError, "complete preceding cohort"):
            chart(parent, runs, [earlier[:18]])
        svg = chart(parent, runs, [earlier])
        self.assertEqual(svg, path.with_suffix(".svg").read_text())
        ticks = [e for e in ElementTree.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")
                 if e.get("text-anchor") == "middle" and e.get("font-size") == "12"]
        self.assertEqual([e.text for e in ticks], ["12,288", "15,360", "18,432", "21,504", "24,576"]*3)
        positions = [float(e.get("x")) for e in ticks]
        self.assertGreaterEqual(min(b-a for a, b in zip(positions, positions[1:])), 60)
        diagnostic = csv(runs, retained)
        self.assertEqual(97, len(diagnostic.splitlines()))
        self.assertEqual(diagnostic, path.with_suffix(".csv").read_bytes())
        self.assertTrue(all(map(controls_pass, runs)))
        lines = (ROOT/"BA24576-2.md").read_text().splitlines()
        changes = []
        for r in runs:
            seed = str(r["design"]["seed"])
            arch, signal = r["design"]["cell"].title().split("_")
            last = r["rows"][-1]
            counts = [str(last["scores"][s]["cells"][k]["stages"][-1]["exact"])
                      for s in ("practice", "validation") for k in ("familiar", "omitted")]
            self.assertIn("|"+"|".join([seed+" "+signal, arch, *counts])+"|", lines)
            self.assertTrue(any(line.startswith(f"|{seed}|{arch}|{last['train_s']:.2f}|{r['elapsed']:.2f}|")
                                for line in lines))
            self.assertEqual(sum(r["retention"]), 0)
            for label, group in (("Familiar", "familiar"), ("BA", "omitted")):
                x = describe(last["scores"]["validation"]["cells"][group])
                miss = int(group == "familiar" and r["design"]["cell"] == "sequence_trace")
                self.assertEqual(x["stop"], x["n"]-miss)
                loc = ["/".join(str(x[a+"_"+b]) for b in ("first", "second", "both", "exact_both"))
                       for a in ("native", "trace")]
                edits = ["/".join(str(x[a+"_"+b]) for b in ("both", "flips")) for a in ("key", "order")]
                self.assertIn("|"+"|".join([label, seed, arch, *loc, *edits])+"|", lines)
            for row in r["rows"]:
                for split, panel in row["scores"].items():
                    for group, part in panel["cells"].items():
                        delta = part.get("change", {})
                        if part["stages"][-1]["strict"] or sum(delta.values()):
                            changes.append((seed, arch, row["step"], split, group, delta))
                if signal == "Trace":
                    samples = list(measure(row, "validation", 576))
                    trace, answer = samples[3], samples[-1]
                    lo, hi = trace["bb_only"]
                    interval = str(lo) if lo == hi else f"{lo}–{hi}"
                    self.assertIn(f"|{row['step']:,}|{arch}|{trace['familiar']}|{trace['ba']}|"
                                  f"{interval}|{answer['answer_both']}/{answer['answer_flips']}|", lines)
        gain = dict(gained=1, retained=0, lost=0)
        loss = dict(gained=0, retained=0, lost=1)
        self.assertEqual(changes, [("7613", "Packet", 21504, "practice", "familiar", gain),
                                   ("7613", "Packet", 24576, "practice", "familiar", loss),
                                   ("7614", "Sequence", 24576, "practice", "familiar", gain)])

    def test_second_six_24576(self):
        self.check_rotation(4, "37edc8686a582b6c2cc77c0489eab35ef9b519eb8afcdafdfd0eed476f056e5c")

    def test_third_six_24576(self):
        self.check_rotation(6, "db52a28432927f802e1ad4deb275ea6f1c3d0a7841b9a0c4dd3a510605f077cd")

    def check_rotation(self, rotation, pin):
        from hashlib import sha256
        from tools.residual.reader_ba_diagnostic import describe
        from tools.residual.reader_ba_instructions import measurements

        earlier = [r for suffix in ("6", "rotation4", "rotation6", "rotation8")
                   for r in load(ROOT/f"ba12288-{suffix}.jsonl")]
        paths = [ROOT/f"ba24576-rotation{j}.jsonl" for j in range(2, rotation+1, 2)]
        runs = [r for p in paths for r in load(p)]
        lines = (ROOT/f"BA24576-{rotation}.md").read_text().splitlines()
        digest = sha256(b"".join(p.read_bytes() for p in paths)).hexdigest()
        self.assertEqual(digest, pin)
        self.assertIn(f"`{digest}`.", lines)
        root, retained = anchors()
        self.assertEqual(chart(root, runs, [earlier]), paths[-1].with_suffix(".svg").read_text())
        self.assertEqual(csv(runs[-6:], retained), paths[-1].with_suffix(".csv").read_bytes())
        self.assertTrue(all(map(controls_pass, runs)))
        strict = []
        for p, r in zip(earlier[len(runs)-6:len(runs)], runs[-6:], strict=True):
            seed = str(r["design"]["seed"])
            arch, signal = r["design"]["cell"].title().split("_")
            last = r["rows"][-1]
            self.assertEqual(sum(r["retention"]), 0)
            counts = [str(last["scores"][s]["cells"][k]["stages"][-1]["exact"])
                      for s in ("practice", "validation") for k in ("familiar", "omitted")]
            self.assertIn("|"+"|".join([seed+" "+signal, arch, *counts])+"|", lines)
            self.assertTrue(any(line.startswith(f"|{seed}|{arch}|{last['train_s']:.2f}|{r['elapsed']:.2f}|")
                                for line in lines))
            for label, group in (("Familiar", "familiar"), ("BA", "omitted")):
                x = describe(last["scores"]["validation"]["cells"][group])
                loc = ["/".join(str(x[a+"_"+b]) for b in ("first", "second", "both", "exact_both"))
                       for a in ("native", "trace")]
                edits = ["/".join(str(x[a+"_"+b]) for b in ("both", "flips")) for a in ("key", "order")]
                self.assertIn("|"+"|".join([label, seed, arch, *loc, *edits])+"|", lines)
            pairs = [f"{a['both']}/{b['both']}" for s, layer, _, a, b in
                     measurements(last, {"practice": 768, "validation": 576}) if s == "validation" and layer == 8]
            self.assertIn("|"+"|".join([seed, arch, *pairs])+"|", lines)
            for t in r["rows"]:
                for s, panel in t["scores"].items():
                    for k, c in panel["cells"].items():
                        if c["stages"][-1]["strict"]:
                            strict.append((seed, arch, t["step"], s, k, c["stages"][-1]["strict"]))
            if rotation == 6:
                self.assertEqual([last["scores"]["validation"]["cells"][k]["stages"][-1]["stop"]
                                  for k in ("familiar", "omitted")], [1728, 576])
                if seed == "7614" and arch == "Packet":
                    for t in p["rows"][-1:]+r["rows"]:
                        cells = [t["scores"][s]["cells"]["familiar"]["stages"][-1]
                                 for s in ("practice", "validation")]
                        scores = [str(c[k]) for c in cells for k in ("exact", "strict")]
                        ba = t["scores"]["validation"]["cells"]["omitted"]["stages"][-1]["exact"]
                        self.assertIn(f"|{t['step']:,}|"+"|".join(scores)+f"|{ba}|", lines)
                if seed == "7612" and arch == "Sequence":
                    edits = last["scores"]["validation"]["cells"]["omitted"]["stages"][-1]["edits"]
                    self.assertEqual([edits[e]["flips"] for e in ("first", "alternative")], [12, 397])
                continue
            if seed != "7613":
                continue
            for t in p["rows"][-1:]+r["rows"]:
                cells = t["scores"]["validation"]["cells"]
                f, b = (cells[k]["stages"][-1] for k in ("familiar", "omitted"))
                edits = [f"{b['edits'][e]['both']}/{b['edits'][e]['flips']}"
                         for e in ("first", "second", "alternative")]
                self.assertIn(f"|{arch}|{t['step']:,}|{f['stop']}|{b['stop']}|{b['exact']}|"
                              f"{b['margin']:.3f}|{b['loss']:.3f}|"+"|".join(edits)+"|", lines)
                if arch == "Sequence":
                    self.assertEqual(f["stop"], 1728)
                    stages = [f"{z['stop']}/{z['exact']}" for z in cells["omitted"]["stages"]]
                    self.assertIn(f"|{t['step']:,}|"+"|".join(stages)+"|", lines)
                    if t["step"] == 18432:
                        practice = t["scores"]["practice"]["cells"]
                        self.assertEqual([practice[k]["stages"][-1]["stop"]
                                          for k in ("familiar", "omitted")], [2304, 0])
            if arch == "Sequence":
                missing = 576-b["stop"]
                self.assertEqual([b["edits"][k]["flips"]-missing
                                  for k in ("first", "second", "alternative")], [119, 119, 118])
            else:
                self.assertEqual(last["scores"]["practice"]["cells"]["familiar"]["change"]["lost"], 1)
        seed, step = ("7613", 21504) if rotation == 4 else ("7614", 15360)
        self.assertEqual(strict, [(seed, "Packet", step, "practice", "familiar", 1)])

    def test_complete_24576(self):
        from hashlib import sha256
        from tools.residual.reader_ba_diagnostic import describe, original
        from tools.residual.reader_ba_instructions import measurements
        from tools.residual.reader_ba_long import audit_block

        parent, retained = anchors()
        earlier = original([f"ba12288-{p}.jsonl" for p in ("6", "rotation4", "rotation6", "rotation8")],
                           "d0a56ab3aae9fbfc400a4fe686eefd8d6117c4cc01ebd8c183c7bf413744f66d")
        pin = "9a6bdf7b73e530e765920a6f058539ad5bd6d2ce3e19ad6af9d400eb237e494e"
        runs = original([f"ba24576-rotation{i}.jsonl" for i in (2, 4, 6, 8)], pin)
        effects = audit_block(earlier, runs, 12288)
        self.assertEqual(len(effects), 6)
        for value in effects.values():
            self.assertEqual(value, dict(delta=[0, 0, 0], low=0, high=0))
        self.assertTrue(all(map(controls_pass, runs)))
        self.assertEqual(chart(parent, runs, [earlier]), (ROOT/"ba24576-rotation8.svg").read_text())
        self.assertEqual(csv(runs[-6:], retained), (ROOT/"ba24576-rotation8.csv").read_bytes())
        self.assertEqual(sha256(csv(runs, retained)).hexdigest(),
                         "8490f4caee7ceca44b4ee469764ef5514ddd91f6c3b7dfa01be55f46d8d304af")
        self.check_complete_report(runs, 24576, pin, [
            (7613, "packet_trace", 21504, "practice", "familiar"),
            (7614, "sequence_both", 24576, "practice", "familiar"),
            (7613, "packet_both", 21504, "practice", "familiar"),
            (7614, "packet_answer", 15360, "practice", "familiar"),
            (7612, "packet_shift", 18432, "practice", "familiar"),
            (7614, "packet_trace", 21504, "practice", "familiar"),
            (7613, "sequence_answer", 24576, "practice", "familiar"),
        ])
        lines = (ROOT/"BA24576-8.md").read_text().splitlines()
        for run in runs:
            for row in run["rows"]:
                for panel in row["scores"].values():
                    for cell in panel["cells"].values():
                        self.assertLessEqual(cell["stages"][-1]["strict"], 1)
                        self.assertEqual(cell.get("change", {}).get("retained", 0), 0)
        for run in runs[-6:]:
            arch = run["design"]["cell"].split("_")[0].title()
            seed = str(run["design"]["seed"])
            pairs = [f"{a['both']}/{b['both']}" for s, layer, _, a, b in
                     measurements(run["rows"][-1], {"practice": 768, "validation": 576})
                     if s == "validation" and layer == 8]
            self.assertIn("|"+"|".join([seed, arch, *pairs])+"|", lines)
        for split in ("practice", "validation"):
            for group, label in (("familiar", "Familiar"), ("omitted", "BA")):
                for arch in ("packet", "sequence"):
                    cols = [split.title(), label, arch.title()]
                    sets = [[describe(r["rows"][-1]["scores"][split]["cells"][group]) for r in block
                             if r["design"]["cell"].startswith(arch+"_")] for block in (earlier, runs)]
                    for field in ("exact", "key_both", "order_both"):
                        before, after = [[x[field] for x in block] for block in sets]
                        diffs = [b-a for a, b in zip(before, after, strict=True)]
                        if split == "practice" and group == "familiar" and field != "order_both":
                            self.assertGreater(min(diffs), 0)
                        cols.append(f"{sum(before)}→{sum(after)} ({sum(d > 0 for d in diffs)}/{sum(d < 0 for d in diffs)})")
                    self.assertIn("|"+"|".join(cols)+"|", lines)
