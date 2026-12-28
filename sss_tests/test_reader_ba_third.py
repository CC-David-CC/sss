"""Replay the paired aggregate BA results at 36,864 updates."""

import unittest

from tools.residual.reader_ba_chart import render as chart
from tools.residual.reader_ba_diagnostic import ROOT, anchors, describe, original, render
from tools.residual.reader_ba_instructions import measurements
from tools.residual.reader_ba_long import controls_pass


class BlockReplay(unittest.TestCase):
    end = 36864

    @classmethod
    def setUpClass(cls):
        cls.root, cls.retained = anchors()
        cls.first = original([f"ba12288-{s}.jsonl" for s in ("6", "rotation4", "rotation6", "rotation8")],
                             "d0a56ab3aae9fbfc400a4fe686eefd8d6117c4cc01ebd8c183c7bf413744f66d")
        cls.second = original([f"ba24576-rotation{j}.jsonl" for j in (2, 4, 6, 8)],
                              "9a6bdf7b73e530e765920a6f058539ad5bd6d2ce3e19ad6af9d400eb237e494e")
        cls.earlier = [cls.first, cls.second]

    def verify(self, rotation, pin):
        lines = (ROOT/f"BA{self.end}-{rotation}.md").read_text().splitlines()
        self.assertIn(f"`{pin}`.", lines)
        runs = original([f"ba{self.end}-rotation{j}.jsonl" for j in range(2, rotation+1, 2)], pin)
        self.assertEqual(len(runs), 3*rotation)
        path = ROOT/f"ba{self.end}-rotation{rotation}"
        self.assertEqual(chart(self.root, runs, self.earlier), path.with_suffix(".svg").read_text())
        self.assertEqual(render(runs[-6:], self.retained), path.with_suffix(".csv").read_bytes())
        self.assertTrue(all(map(controls_pass, runs)))
        for run in runs[-6:]:
            seed = str(run["design"]["seed"])
            arch, signal = run["design"]["cell"].title().split("_")
            last = run["rows"][-1]
            self.assertTrue(any(line.startswith(f"|{seed}|{arch}|{last['train_s']:.2f}|{run['elapsed']:.2f}|")
                                for line in lines))
            counts = [str(last["scores"][s]["cells"][k]["stages"][-1]["exact"])
                      for s in ("practice", "validation") for k in ("familiar", "omitted")]
            self.assertIn("|"+"|".join([seed+" "+signal, arch, *counts])+"|", lines)
            for label, group in (("Familiar", "familiar"), ("BA", "omitted")):
                x = describe(last["scores"]["validation"]["cells"][group])
                loc = ["/".join(str(x[a+"_"+b]) for b in ("first", "second", "both", "exact_both"))
                       for a in ("native", "trace")]
                edits = ["/".join(str(x[a+"_"+b]) for b in ("both", "flips")) for a in ("key", "order")]
                self.assertIn("|"+"|".join([label, seed, arch, *loc, *edits])+"|", lines)
            pairs = [f"{a['both']}/{b['both']}" for s, layer, _, a, b in
                     measurements(last, {"practice": 768, "validation": 576}) if s == "validation" and layer == 8]
            self.assertIn("|"+"|".join([seed, arch, *pairs])+"|", lines)
        return runs, lines


class ThirdBlock(BlockReplay):
    def test_first_six(self):
        runs, lines = self.verify(2, "167de76c1394ac1e32333f1714473cc2df2a9dfac755ef174f6d653d796aa025")
        strict = []
        for old, run in zip(self.second[:6], runs, strict=True):
            self.assertEqual(sum(run["retention"]), 0)
            arch, signal = run["design"]["cell"].title().split("_")
            strict.append([r["scores"]["practice"]["cells"]["familiar"]["stages"][-1]["strict"]
                           for r in run["rows"]])
            pooled = []
            for t in old["rows"][-1:]+run["rows"]:
                p, q, v, w = [t["scores"][s]["cells"][k] for s in ("practice", "validation")
                              for k in ("familiar", "omitted")]
                f, b = describe(p), describe(q)
                if t["step"] > 24576:
                    self.assertEqual([describe(c)["strict"] for c in (q, v, w)], [0, 0, 0])
                if signal == "Trace":
                    hits = "|".join(str(describe(c)["exact"]) for c in (p, q, v, w))
                    self.assertIn(f"|{t['step']:,}|{arch}|{hits}|", lines)
                if signal == "Both":
                    self.assertTrue(all(x["stop"] == x["n"] for x in map(describe, (p, q, v, w))))
                    hits = "|".join(str(f[k]) for k in ("exact", "key_both", "order_both", "strict"))
                    self.assertIn(f"|{arch}|{t['step']:,}|{hits}|{b['exact']}|−{-b['margin']:.3f}|", lines)
                    total = f["exact"]+b["exact"]
                    pooled.append((total, sum(c["stages"][-1]["common"]["exact"] for c in (p, q))-5*total))
                    if arch == "Sequence" and t["step"] > 27648:
                        change = p["change"]
                        previous = change["retained"]+change["lost"]
                        self.assertIn(f"|{t['step']:,}|{previous}|{f['strict']}|{change['retained']}|"
                                      f"{change['lost']}|{change['gained']}|", lines)
            if signal == "Both":
                pairs = [(a["both"], z["both"]) for s, l, _, a, z in
                         measurements(t, {"practice": 768, "validation": 576}) if s == "practice" and l == 8]
                self.assertIn("|"+arch+"|"+"|".join(f"{a}/{z}" for a, z in pairs)+"|", lines)
                if arch == "Sequence":
                    self.assertEqual((pooled[0], pooled[-1]), ((689, 348), (2134, 296)))
                    self.assertEqual(f["strict"]-min(pairs[0][1], pairs[2][1])-pairs[1][1], 26)
                    self.assertEqual(f["exact"]-f["native_exact_both"]-f["trace_exact_both"], 1157)
                    self.assertEqual((b["native_first"], b["native_second"], b["trace_first"], b["trace_second"]),
                                     (760, 0, 763, 0))
                else:
                    self.assertEqual((pooled[0], pooled[-1]), ((430, 366), (567, 343)))
        self.assertEqual(strict, [[0]*4, [0]*4, [0, 0, 0, 1], [0, 0, 0, 1], [1, 0, 0, 0], [1, 19, 25, 48]])

    def test_second_six(self):
        runs, lines = self.verify(4, "40e6ac9562d4ca9f39e57b3d1b8057c493270cd605864e3c3f858e8a5fe854ce")
        for old, run in zip(self.second[6:12], runs[6:], strict=True):
            arch, signal = run["design"]["cell"].title().split("_")
            seed = run["design"]["seed"]
            self.assertEqual(self.retained[seed, arch.lower()+"_route_shift"], 0)
            self.assertEqual(self.retained[seed, arch.lower()+"_route"],
                             {(7613, "Packet"): 1088, (7614, "Packet"): 1102}.get((seed, arch), 0))
            final = run["rows"][-1]
            self.assertEqual(sum(run["retention"]), 0)
            expected = {("Both", "Sequence"): 6, ("Both", "Packet"): 1,
                        ("Trace", "Sequence"): 1}.get((signal, arch), 0)
            change = final["scores"]["practice"]["cells"]["familiar"]["change"]
            self.assertEqual(change, dict(retained=0, gained=expected, lost=expected if signal == "Both" else 0))
            timeline = []
            for row in old["rows"][-1:]+run["rows"]:
                f, b, v, w = [describe(row["scores"][panel]["cells"][family])
                              for panel in ("practice", "validation") for family in ("familiar", "omitted")]
                self.assertEqual((b["strict"], v["strict"], w["strict"]), (0, 0, 0))
                timeline.append(f["strict"])
                if signal != "Both":
                    continue
                fields = ("stop", "exact", "key_flips", "order_flips")
                counts = "|".join(str(w[k]) for k in fields)
                self.assertIn(f"|{arch}|{row['step']:,}|{counts}|−{-w['margin']:.3f}|", lines)
                familiar = "|".join(str(f[k]) for k in ("exact", "key_both", "order_both", "strict"))
                self.assertIn(f"|{arch}|{row['step']:,}|{familiar}|", lines)
            self.assertEqual(timeline, [0, 0, 0, change["lost"], expected])
            if signal == "Both":
                edits = [f"{a['both']}/{z['both']}" for s, layer, _, a, z in
                         measurements(final, {"practice": 768, "validation": 576})
                         if s == "practice" and layer == 8]
                self.assertIn("|"+arch+"|"+"|".join(edits)+"|", lines)
                if arch == "Sequence":
                    self.assertEqual((w["stop"], w["exact"], w["key_flips"], w["key_both"]), (576, 5, 109, 0))
                    self.assertEqual((w["native_both"], w["native_exact_both"]), (8, 0))

    def test_third_six(self):
        runs, lines = self.verify(6, "011e890292bfd4c4a5521479569645ed4d2c7fbbd5168a0fb5a90e768130fac4")
        located = correct = 0
        for old, run in zip(self.second[12:18], runs[12:], strict=True):
            arch, signal = run["design"]["cell"].title().split("_")
            timeline = []
            for row in old["rows"][-1:]+run["rows"]:
                f, b, v, w = [describe(row["scores"][panel]["cells"][family])
                              for panel in ("practice", "validation") for family in ("familiar", "omitted")]
                self.assertEqual((b["strict"], v["strict"], w["strict"]), (0, 0, 0))
                timeline.append(f["strict"])
                if signal == "Shift":
                    hits = "|".join(str(f[k]) for k in ("exact", "key_both", "order_both", "strict"))
                    loc = f"{w['trace_first']}/{w['trace_second']}"
                    self.assertIn(f"|{arch}|{row['step']:,}|{hits}|{loc}|", lines)
            self.assertEqual(timeline, {("Sequence", "Both"): [0, 0, 0, 1, 0],
                                        ("Sequence", "Shift"): [0, 0, 0, 1, 0],
                                        ("Packet", "Shift"): [0, 0, 0, 0, 1]}.get((arch, signal), [0]*5))
            self.assertEqual(sum(run["retention"]), 0)
            located += w["native_both"]
            correct += w["native_exact_both"]
        self.assertEqual((located, correct), (7, 0))

    def test_all_24(self):
        runs, lines = self.verify(8, "306345ca76622ee248581602ce8e51767108282b44ba58951904bfc7136084d1")
        panels = [(s, k) for s in ("practice", "validation") for k in ("familiar", "omitted")]
        endpoints = {}
        final_changes = []
        for old, run in zip(self.second, runs, strict=True):
            seed, cell = (run["design"][k] for k in ("seed", "cell"))
            self.assertEqual((old["design"]["seed"], old["design"]["cell"]), (seed, cell))
            self.assertEqual(sum(run["retention"]), 0)
            for row in old["rows"][-1:]+run["rows"]:
                f, b, v, w = [describe(row["scores"][s]["cells"][k]) for s, k in panels]
                self.assertEqual((v["strict"], w["strict"]), (0, 0))
                expected = int((seed, cell, row["step"]) == (7614, "packet_trace", 36864))
                self.assertEqual(b["strict"], expected)
                if seed == 7612 and cell.endswith("_shift"):
                    arch = cell.split("_")[0].title()
                    hits = "|".join(str(f[k]) for k in ("exact", "key_both", "order_both", "strict"))
                    self.assertIn(f"|{arch}|{row['step']:,}|{hits}|{w['exact']}|", lines)
            endpoints[seed, cell] = [x["exact"] for x in (f, b, v, w)]
            change = row["scores"]["practice"]["cells"]["familiar"]["change"]
            self.assertEqual(change["retained"], 4 if (seed, cell) == (7614, "sequence_both") else 0)
            final_changes.append(change)
        self.assertEqual([sum(c[k] for c in final_changes) for k in ("retained", "lost", "gained")],
                         [4, 38, 80])
        for cell in {c for _, c in endpoints}:
            counts = zip(*(endpoints[seed, cell] for seed in (7612, 7613, 7614)), strict=True)
            cols = cell.title().split("_")+["/".join(map(str, row)) for row in counts]
            self.assertIn("|"+"|".join(cols)+"|", lines)
        for split, group in panels:
            for arch in ("packet", "sequence"):
                cols = [split.title(), "Familiar" if group == "familiar" else "BA", arch.title()]
                sets = [[describe(r["rows"][-1]["scores"][split]["cells"][group]) for r in block
                         if r["design"]["cell"].startswith(arch+"_")] for block in (self.second, runs)]
                for field in ("exact", "key_both", "order_both"):
                    before, after = [[x[field] for x in block] for block in sets]
                    diffs = [b-a for a, b in zip(before, after, strict=True)]
                    if (split, group) == ("practice", "familiar") and field != "order_both":
                        self.assertGreater(min(diffs), 0)
                    wins, losses = sum(d > 0 for d in diffs), sum(d < 0 for d in diffs)
                    cols.append(f"{sum(before)}→{sum(after)} ({wins}/{losses})")
                self.assertIn("|"+"|".join(cols)+"|", lines)
