"""Verify every published architecture pair through 49,152 updates."""

from sss_tests.test_reader_ba_third import BlockReplay
from tools.residual.reader_ba_diagnostic import describe, original
from tools.residual.reader_ba_instructions import measurements


class FourthBlock(BlockReplay):
    end = 49152

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.third = original([f"ba36864-rotation{j}.jsonl" for j in (2, 4, 6, 8)],
                             "306345ca76622ee248581602ce8e51767108282b44ba58951904bfc7136084d1")
        cls.earlier.append(cls.third)

    def test_first_six(self):
        runs, lines = self.verify(2, "54e5cb1f7f819a40daf73e1030edf8fe8a87975cdd98db9bf5b2d5b9ed24e01d")
        for parent, run in zip(self.third[:6], runs, strict=True):
            seed = run["design"]["seed"]
            arch, signal = run["design"]["cell"].title().split("_")
            self.assertEqual(sum(run["retention"]), 0)
            self.assertEqual(self.retained[seed, arch.lower()+"_route"] >= 0.9*1152,
                             arch == "Packet" and seed in (7613, 7614))
            self.assertEqual(self.retained[seed, arch.lower()+"_route_shift"], 0)
            pooled = []
            familiar_orders = []
            for row in parent["rows"][-1:]+run["rows"]:
                step = row["step"]
                cells = [row["scores"][split]["cells"][group] for split in ("practice", "validation")
                         for group in ("familiar", "omitted")]
                f, b, v, w = map(describe, cells)
                self.assertEqual((v["strict"], w["strict"]), (0, 0))
                self.assertEqual(b["strict"], int((seed, arch, step) == (7614, "Packet", 49152)))
                total = f["exact"]+b["exact"]
                reordered = sum(c["stages"][-1]["common"]["exact"] for c in cells[:2])-5*total
                pooled.append((total, reordered))
                familiar_orders.append((f["exact"], v["order_both"]))
                keys = ("exact", "key_both", "order_both")
                familiar = [f[k] for k in keys]
                if signal == "Trace":
                    counts = familiar+[v[k] for k in keys]
                    self.assertIn(f"|{arch}|{step:,}|"+"|".join(map(str, counts))+"|", lines)
                if signal == "Both":
                    counts = familiar+[f["strict"], b["exact"], b["strict"], total, reordered]
                    self.assertIn(f"|{seed}|{arch}|{step:,}|"+"|".join(map(str, counts))+"|", lines)
                    if arch == "Sequence" and step > 39936:
                        change = cells[0]["change"]
                        self.assertIn(f"|{step:,}|{change['retained']}|{change['lost']}|{change['gained']}|", lines)
            retained = {(7613, "Packet"): 1, (7614, "Packet"): 1, (7614, "Sequence"): 26}
            if signal == "Answer":
                expected = {"Packet": [(271, 72), (347, 68)], "Sequence": [(351, 142), (496, 63)]}
                self.assertEqual(familiar_orders[::4], expected[arch])
            self.assertEqual(cells[0]["change"]["retained"], retained.get((seed, arch), 0))
            self.assertEqual([c["change"]["retained"] for c in cells[1:]], [0]*3)
            stops = {(7613, "Packet"): (1722, 574), (7614, "Sequence"): (1727, 575)}
            self.assertEqual((v["stop"], w["stop"]), stops.get((seed, arch), (1728, 576)))
            pairs = [(x["both"], y["both"]) for split, layer, _, x, y in
                     measurements(row, {"practice": 768, "validation": 576})
                     if split == "practice" and layer == 8]
            self.assertIn(f"|{seed}|{arch}|"+"|".join(f"{x}/{y}" for x, y in pairs)+"|", lines)
            if signal == "Trace" and arch == "Packet":
                self.assertEqual((pooled[0], pooled[-1]), ((627, 377), (1250, 347)))
                self.assertEqual([w["trace_first"], w["trace_both"], w["trace_exact_both"],
                                  w["native_first"]], [505, 3, 0, 0])
            if signal == "Both" and arch == "Sequence":
                self.assertEqual(f["strict"]-min(pairs[0][1], pairs[2][1])-pairs[1][1], 40)
                self.assertEqual((b["stop"], round(b["margin"], 3)), (767, -13.463))
                self.assertEqual((w["trace_second"], w["native_second"]), (0, 0))

    def test_second_six(self):
        runs, lines = self.verify(4, "45358afe18fb9b1abd66c1d059d1ee44ad8383a799fa1bc1e1ab6316c399654b")
        for parent, run in zip(self.third[6:12], runs[-6:], strict=True):
            seed = run["design"]["seed"]
            arch, signal = run["design"]["cell"].title().split("_")
            self.assertEqual(sum(run["retention"]), 0)
            history = []
            for row in parent["rows"][-1:]+run["rows"]:
                cells = [row["scores"][split]["cells"][kind] for split in ("practice", "validation")
                         for kind in ("familiar", "omitted")]
                f, b, v, w = map(describe, cells)
                step = row["step"]
                self.assertEqual((b["strict"], v["strict"], w["strict"]), (0, 0, 0))
                history.append((f["exact"], v["order_both"]))
                if signal == "Both":
                    fit = [f[k] for k in ("exact", "key_both", "order_both", "strict")]
                    fit.extend([b["exact"], b["strict"]])
                    self.assertIn(f"|{arch}|{step:,}|"+"|".join(map(str, fit))+"|", lines)
                    ranks = [w[k] for k in ("native_first", "native_second", "native_both",
                                            "native_exact_both", "stop", "exact")]
                    self.assertIn(f"|{arch}|{step:,}|"+"|".join(map(str, ranks))+f"|{w['margin']:.3f}|", lines)
                    if arch == "Packet":
                        self.assertEqual(w["native_second"], 0)
            changes = [c["change"]["retained"] for c in cells]
            stops = (v["stop"], w["stop"])
            self.assertEqual(stops, (1715, 574) if (seed, arch) == (7613, "Packet") else (1728, 576))
            expected = {(7613, "Packet"): 1, (7613, "Sequence"): 23}
            self.assertEqual(changes, [expected.get((seed, arch), 0), 0, 0, 0])
            if signal == "Both":
                self.assertEqual((cells[0]["change"]["lost"], cells[0]["change"]["gained"]),
                                 (5, 13) if arch == "Packet" else (28, 28))
                if arch == "Packet":
                    self.assertEqual((w["native_first"], w["native_exact_first_only"]), (576, 48))
                    self.assertEqual((v["native_both"], v["native_exact_both"]), (356, 59))
                else:
                    self.assertEqual((w["key_flips"], w["key_both"]), (246, 1))
            else:
                endpoints = {(7612, "Packet"): [(385, 119), (493, 54)],
                             (7612, "Sequence"): [(340, 94), (387, 120)],
                             (7614, "Packet"): [(399, 127), (850, 40)],
                             (7614, "Sequence"): [(339, 137), (381, 128)]}
                self.assertEqual(history[::4], endpoints[seed, arch])
            instruction = [f"{a['both']}/{b['both']}" for split, layer, _, a, b in
                           measurements(row, {"practice": 768, "validation": 576})
                           if split == "practice" and layer == 8]
            self.assertIn(f"|{seed}|{arch}|"+"|".join(instruction)+"|", lines)

    def test_third_six(self):
        runs, lines = self.verify(6, "7d3d66805c59a65c286b9e8a4aea283d1148e2ed21d381cb8b04456436b1b96f")
        for parent, run in zip(self.third[12:18], runs[-6:], strict=True):
            seed = run["design"]["seed"]
            arch, signal = run["design"]["cell"].title().split("_")
            self.assertEqual(sum(run["retention"]), 0)
            first, orders = [], []
            for row in parent["rows"][-1:]+run["rows"]:
                cells = [row["scores"][split]["cells"][kind] for split in ("practice", "validation")
                         for kind in ("familiar", "omitted")]
                f, b, v, w = map(describe, cells)
                step = row["step"]
                self.assertEqual((v["strict"], w["strict"]), (0, 0))
                self.assertEqual(b["strict"], int((seed, arch, step) == (7613, "Packet", 43008)))
                first.append(w["native_first"])
                orders.append((v["exact"], v["order_both"]))
                if signal == "Both":
                    counts = [v["native_first"]]
                    counts += [w[k] for k in ("native_first", "trace_first", "native_second", "native_both",
                                             "native_exact_both", "stop", "exact")]
                    self.assertIn(f"|{arch}|{step:,}|"+"|".join(map(str, counts))+"|", lines)
                if signal == "Shift":
                    counts = [f[k] for k in ("exact", "key_both", "order_both", "strict")]
                    counts.extend([b["exact"], b["strict"], v["order_both"]])
                    self.assertIn(f"|{arch}|{step:,}|"+"|".join(map(str, counts))+"|", lines)
            shifted_packet = (seed, arch) == (7613, "Packet")
            self.assertEqual((v["stop"], w["stop"]), (1723, 575) if shifted_packet else (1728, 576))
            self.assertEqual([c["change"]["retained"] for c in cells], [2*int(shifted_packet), 0, 0, 0])
            if shifted_packet:
                self.assertEqual((f["native_exact_both"], f["trace_exact_both"]), (3, 429))
                self.assertEqual(f["exact"]-f["native_exact_both"]-f["trace_exact_both"], 1142)
                self.assertEqual((cells[0]["change"]["lost"], cells[0]["change"]["gained"]), (8, 19))
            if signal == "Both" and arch == "Sequence":
                self.assertEqual(first[2]-first[3], 532)
            if signal == "Answer":
                expected = {"Packet": [(201, 145), (201, 129)], "Sequence": [(200, 171), (200, 178)]}
                self.assertEqual(orders[::4], expected[arch])
            pairs = [f"{a['both']}/{b['both']}" for split, layer, _, a, b in
                     measurements(row, {"practice": 768, "validation": 576})
                     if split == "practice" and layer == 8]
            self.assertIn(f"|{seed}|{arch}|"+"|".join(pairs)+"|", lines)

    def test_complete_comparison(self):
        runs, lines = self.verify(8, "66afd9f687d90622101ec47e945b98508d427c822a1ddf5ce8f160aaf23029d0")
        self.check_first_row_mass(runs, lines)
        blocks = [*self.earlier, runs]
        for line in cost_rows(blocks):
            self.assertIn(line, lines)
        for seed in (7612, 7613, 7614):
            for signal in ("both", "answer", "trace", "shift"):
                totals = [0, 0]
                for block in blocks:
                    pair = {r["design"]["cell"]: r for r in block if r["design"]["seed"] == seed}
                    packet, sequence = [pair[a+"_"+signal] for a in ("packet", "sequence")]
                    for k in ("initial", "practice", "tables", "order", "steps", "tokens"):
                        self.assertEqual(packet["design"][k], sequence["design"][k])
                    for i, run in enumerate((packet, sequence)):
                        totals[i] += run["rows"][-1]["train_s"]
                ratio = totals[0]/totals[1]
                self.assertIn(f"|{seed}|{signal.title()}|{totals[0]:.1f}|{totals[1]:.1f}|{ratio:.3f}|", lines)
        panels = [(s, k) for s in ("practice", "validation") for k in ("familiar", "omitted")]
        for block in blocks:
            step = block[0]["rows"][-1]["step"]
            peaks = [max(r["scores"][s]["cells"][g]["stages"][-1]["strict"]
                         for run in block for r in run["rows"]) for s, g in panels]
            self.assertIn(f"|{step:,}|"+"|".join(map(str, peaks))+"|", lines)
            self.assertTrue(all(not any(r["retention"]) for r in block))
        from tools.residual.reader_ba_location_edits import contrasts
        from tools.residual.reader_ba_diagnostic import rows

        comparisons = list(contrasts(rows(runs, self.retained), self.end))
        familiar = [x for x in comparisons if (x["split"], x["program"], x["control"]) ==
                    ("validation", "familiar", "shift")]
        self.assertEqual(len(familiar), 6)
        self.assertTrue(all(x["delta_joint"] > 0 for x in familiar))
        measures = ["located", "joint", "located_wrong", "exact_elsewhere", "exact"]
        self.assertEqual([sum(x["delta_"+k] for x in familiar) for k in measures], [1007, 141, 866, -219, -78])
        omitted = [x for x in comparisons if (x["split"], x["program"], x["control"]) ==
                   ("validation", "omitted", "shift")]
        self.assertEqual((sum(x["both_joint"] for x in omitted), sum(x["both_exact"] for x in omitted)), (2, 255))
        high_fit = 0
        grouped = {}
        for parent, run in zip(self.third, runs, strict=True):
            seed, cell = (run["design"][key] for key in ("seed", "cell"))
            self.assertEqual((parent["design"]["seed"], parent["design"]["cell"]), (seed, cell))
            self.assertEqual(run["design"]["parent"], parent["sha256"])
            self.assertEqual(sum(run["retention"]), 0)
            scores = run["rows"][-1]["scores"]
            f, _, v, _ = [describe(scores[s]["cells"][k]) for s, k in panels]
            if 10*f["exact"] >= 9*f["n"]:
                high_fit += 1
                cols = [str(seed), *cell.title().split("_")]
                cols += [str(f[k]) for k in ("exact", "key_both", "order_both", "strict")]
                cols += [str(v[k]) for k in ("exact", "order_both")]
                self.assertIn("|"+"|".join(cols)+"|", lines)
            grouped.setdefault(cell, {})[seed] = [scores[s]["cells"][g]["stages"][-1]["exact"]
                                                  for s, g in panels]
            for row in run["rows"]:
                for s, g in panels:
                    stage = row["scores"][s]["cells"][g]["stages"][-1]
                    self.assertLess(10*stage["strict"], 9*stage["common"]["families"])
        self.assertEqual(high_fit, 3)
        for cell, results in grouped.items():
            totals = zip(*(results[seed] for seed in (7612, 7613, 7614)), strict=True)
            fields = cell.title().split("_")+["/".join(map(str, counts)) for counts in totals]
            self.assertIn("|"+"|".join(fields)+"|", lines)
        for split, group in panels:
            label = "Familiar" if group == "familiar" else "BA"
            panel = [run["rows"][-1]["scores"][split]["cells"][group] for run in runs]
            changes = [sum(c["change"][k] for c in panel) for k in ("retained", "lost", "gained")]
            self.assertIn(f"|{split.title()}|{label}|"+"|".join(map(str, changes))+"|", lines)
            for arch in ("packet", "sequence"):
                cols = [split.title(), label, arch.title()]
                sets = [[describe(r["rows"][-1]["scores"][split]["cells"][group]) for r in block
                         if r["design"]["cell"].startswith(arch+"_")] for block in (self.third, runs)]
                for field in ("exact", "key_both", "order_both"):
                    before, after = [[x[field] for x in block] for block in sets]
                    diffs = [b-a for a, b in zip(before, after, strict=True)]
                    wins, losses = sum(d > 0 for d in diffs), sum(d < 0 for d in diffs)
                    cols.append(f"{sum(before)}→{sum(after)} ({wins}/{losses})")
                self.assertIn("|"+"|".join(cols)+"|", lines)

    def check_first_row_mass(self, runs, lines):
        seen = set()
        for run in runs:
            seed = run["design"]["seed"]
            arch, signal = run["design"]["cell"].title().split("_")
            if signal != "Both":
                continue
            pair = [r for r in run["rows"] if r["step"] in (43008, 46080)]
            self.assertEqual([r["step"] for r in pair], [43008, 46080])
            seen.add((seed, arch))
            fields = [str(seed), arch]
            for panel, size in (("familiar", 1728), ("omitted", 576)):
                parts = [r["scores"]["validation"]["cells"][panel] for r in pair]
                scores = [describe(p) for p in parts]
                self.assertEqual([r["n"] for r in scores], [size, size])
                weights = [p["stages"][1]["mass"][0] for p in parts]
                self.assertTrue(all(0 <= w <= 1 for w in weights))
                fields.append(" → ".join(f"{w:.5f}" for w in weights))
                keys = ["native_first"]
                if panel == "omitted":
                    keys += ["native_exact_both", "trace_first", "exact"]
                fields.extend(" → ".join(str(r[k]) for r in scores) for k in keys)
            self.assertIn("|"+"|".join(fields)+"|", lines)
        self.assertEqual(seen, {(s, a) for s in (7612, 7613, 7614) for a in ("Packet", "Sequence")})


def cost_rows(blocks):
    """Rebuild costs of continuing all matched readers from 2,304."""
    for arch in ("packet", "sequence"):
        runs = [r for block in blocks for r in block if r["design"]["cell"].startswith(arch+"_")]
        positions = sum(r["design"]["tokens"] for r in runs)
        updates = sum(r["rows"][-1]["train_s"] for r in runs)
        startup = sum(r[k] for r in runs for k in ("setup_s", "restore_s", "boundary_s", "split_s"))
        probes = sum(q["probe_s"] for r in runs for q in r["rows"])
        saves = sum(r["save_s"] for r in runs)
        seconds = sum(r["elapsed"] for r in runs)
        peak = max(r["peak"] for r in runs)
        yield (f"|{arch.title()}|{positions:,}|{updates:.1f}|{startup:.1f}|{probes:.1f}|{saves:.1f}|"
               f"{seconds:.1f}|{positions/updates:,.0f}|{positions/seconds:,.0f}|{peak:,}|")
