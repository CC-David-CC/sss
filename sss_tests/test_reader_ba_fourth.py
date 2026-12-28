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
