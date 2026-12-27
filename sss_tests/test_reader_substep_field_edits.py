import unittest

from tools.residual.reader_substeps_field_edits import rate


class CumulativeCost(unittest.TestCase):
    @staticmethod
    def segment(initial, hits, kept):
        def panel(strict, retained):
            conflict = dict(membership=dict(strict=strict, n=1072), change=dict(retained=retained))
            return dict(fresh=dict(selection=dict(conflict=conflict)))
        return dict(boundary=panel(initial, 0), elapsed=9, archive=dict(seconds=1),
                    rows=[dict(train_s=2, scores=panel(hits, kept))])

    def test_every_interval_and_only_the_retained_subset(self):
        runs = [self.segment(0, 10, 0), self.segment(10, 18, 7), self.segment(18, 40, 15)]
        self.assertEqual(rate(runs, "fresh"), (15, 6, 27, 3, 0.5))
        with self.assertRaisesRegex(ValueError, "pair"):
            rate(runs[:1], "fresh")
        with self.assertRaisesRegex(ValueError, "Initial successes"):
            rate(runs[1:], "fresh")


class OriginalReaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools.residual.reader_substeps_long import load
        cls.data = load(24576)

    def test_verified_intervals_and_tables(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_long import ROOT
        from tools.residual.reader_substeps_field_edits import details

        pins = {
            15360: "c3587abebdd44e897a471054e6b3f763d51022451616a3e02c122a4ee6181f81",
            18432: "4491222c0c2fce34a1cf5877dba721f3510a463c6b4041c25092ef1e9b3f83d3",
            21504: "a14001329261223023a2b08b822f6c0fce955c966fc2b44fe86eab769b71216f",
            24576: "4b86a23dd3a869c3f35672253d5108bacea6cbba83a6c524a888534b4aa49324",
        }
        for step, sha in pins.items():
            self.assertEqual(file_sha256(ROOT/f"p4-{step}.jsonl"), sha)
        written = (ROOT/"P4-24576.md").read_text()
        for section in details(self.data).values():
            self.assertEqual(written.count(section), 1)

    def test_strict_selection_and_retention(self):
        expected = {
            7612: [7, 24, 462, 1025, 436],
            7613: [2, 90, 816, 1048, 807],
            7614: [64, 566, 924, 995, 857],
        }
        for seed, runs in self.data.items():
            def conflict(run):
                return run["rows"][0]["scores"]["fresh"]["selection"]["conflict"]
            self.assertEqual([conflict(run)["membership"]["strict"] for run in runs], expected[seed][:4])
            self.assertEqual(rate(runs, "fresh")[0], expected[seed][4])
            self.assertEqual(sum(r["design"]["tokens"] for r in runs), 9830400)
            for r in runs:
                panel = r["rows"][0]["scores"]["fresh"]
                for c in panel["fields"].values():
                    controls = c["controls"]
                    self.assertEqual(controls["solver"]["strict"], 1152)
                    for key in ("identity", "constant", "blind"):
                        self.assertEqual(controls[key]["strict"], 0)
                    self.assertLess(controls["shifted"]["strict"], c["membership"]["strict"])

    def test_shifted_table_can_pass_a_group(self):
        run = self.data[7612][2]
        row, = run["rows"]
        self.assertEqual(row["step"], 21504)
        d = row["scores"]["fresh"]["fields"]["29"]
        self.assertEqual(d["controls"]["shifted"]["strict"], 1)
        self.assertEqual(d["membership"]["strict"], 547)


class FirstRetention(unittest.TestCase):
    def test_fifth_interval(self):
        from tools.residual.reader_substeps_long import ROOT, load
        from tools.residual.reader_substeps_field_edits import details
        from sss.records import file_sha256

        self.assertEqual(file_sha256(ROOT/"p4-27648.jsonl"),
                         "927150cfaade80efbfb57c8df7779883015d14b96b62a47f9db198357567ff4a")
        runs = load(27648)
        text = (ROOT/"P4-27648.md").read_text()
        for key, section in details(runs).items():
            if key in ("gates", "costs"):
                self.assertIn(section, text)
            elif key in ("transitions", "edits", "timing", "rates", "readings"):
                prefix = "|27648|29|" if key in ("transitions", "edits") else "|27648|"
                lines = [line for line in section.splitlines() if prefix in line]
                self.assertEqual(len(lines), 3)
                for line in lines:
                    self.assertIn(line, text)
        expected = {7612: (947, 931), 7613: (1001, 951), 7614: (966, 937)}
        for seed, chain in runs.items():
            self.assertEqual(tuple(rate(chain, p)[0] for p in ("fresh", "validation")), expected[seed])
            end = chain[-1]["rows"][-1]["scores"]
            for split in ("fresh", "validation"):
                for cell in end[split]["fields"].values():
                    c = cell["controls"]
                    self.assertEqual(c["solver"]["strict"], 1152)
                    self.assertTrue(all(c[k]["strict"] == 0 for k in ("identity", "blind", "constant", "shifted")))


class SixthInterval(unittest.TestCase):
    def test_recovery_and_lost_groups(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_long import ROOT, load
        from tools.residual.reader_substeps_field_edits import details

        self.assertEqual(file_sha256(ROOT/"p4-30720.jsonl"),
                         "a02968ceae1c6ff77e9d697422f6c757140984f729f93117c5a3f5009ac52ff2")
        runs = load(30720)
        text = (ROOT/"P4-30720.md").read_text()
        tables = details(runs)
        for key in ("gates", "costs"):
            self.assertIn(tables[key], text)
        for key in ("readings", "failures", "transitions", "edits", "rates", "timing"):
            prefix = "|30720|29|" if key in ("failures", "edits") else "|30720|"
            rows = [s for s in tables[key].splitlines() if prefix in s]
            self.assertEqual(len(rows), 9 if key == "transitions" else 3)
            for row in rows:
                self.assertIn(row, text)
        for seed, chain in runs.items():
            fresh = chain[-1]["rows"][0]["scores"]["fresh"]
            for cell in fresh["fields"].values():
                c = cell["controls"]
                self.assertEqual(c["solver"]["strict"], 1152)
                for k in ("identity", "constant", "blind", "shifted"):
                    self.assertEqual(c[k]["strict"], 0)
            self.assertEqual(fresh["fields"]["29"]["block4"]["right"], 1152)
            kept = [rate(chain, split)[0] for split in ("validation", "fresh")]
            self.assertEqual(kept[0] >= 949 and kept[1] >= 965, seed in (7613, 7614))


class SeventhInterval(unittest.TestCase):
    def test_recovery_and_supplied_loop(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_long import ROOT, load
        from tools.residual.reader_substeps_field_edits import details

        self.assertEqual(file_sha256(ROOT/"p4-33792.jsonl"),
                         "8378b20a13ce837cc3f998e493dd07226f2ad07c34b165d681034fc7e2455273")
        runs = load(33792)
        body = (ROOT/"P4-33792.md").read_text()
        for key, table in details(runs).items():
            if key in ("stages", "controls"):
                continue
            lines = table.splitlines()
            if key not in ("gates", "costs"):
                lines = lines[:2]+[s for s in lines[2:] if s.split("|")[2] == "33792"]
            self.assertIn("\n".join(lines), body)
        for seed, chain in runs.items():
            fresh = chain[-1]["rows"][0]["scores"]["fresh"]
            for cell in fresh["fields"].values():
                controls = cell["controls"]
                self.assertEqual(controls["solver"]["strict"], 1152)
                for name in ("identity", "constant", "blind", "shifted"):
                    self.assertEqual(controls[name]["strict"], 0)
            for split, gate in (("validation", 949), ("fresh", 965)):
                self.assertEqual(rate(chain, split)[0] >= gate, seed != 7612)
            loop = fresh["reuse"]["30"]
            self.assertEqual(loop["free"]["omitted"]["membership"]["strict"],
                             558 if seed == 7612 else 576)
            self.assertEqual(loop["shift"]["omitted"]["exact"], int(seed == 7612))
            self.assertEqual(fresh["native"]["cells"]["omitted"]["membership"]["strict"], 0)
        self.assertIn("|7612|33792|1407|993|838|1072|1060|1014|832|54|182|", body)


class LateFieldReports(unittest.TestCase):
    def check_interval(self, step, digest, retained, paths):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_long import ROOT, load
        from tools.residual.reader_substeps_field_edits import details

        self.assertEqual(file_sha256(ROOT/f"p4-{step}.jsonl"), digest)
        runs = load(step)
        body = (ROOT/f"P4-{step}.md").read_text()
        for key, table in details(runs).items():
            if key in ("stages", "controls"):
                continue
            lines = table.splitlines()
            if key not in ("gates", "costs"):
                lines = lines[:2] + [s for s in lines[2:] if s.split("|")[2] == str(step)]
                self.assertGreater(len(lines), 2)
            self.assertIn("\n".join(lines), body)
        self.assertEqual(set(runs), {7612, 7613, 7614})
        for i, seed in enumerate(sorted(runs)):
            chain = runs[seed]
            scores = chain[-1]["rows"][-1]["scores"]
            kept = tuple(rate(chain, panel)[0] for panel in ("validation", "fresh"))
            self.assertEqual(kept, retained[i])
            for panel in ("validation", "fresh"):
                for cell in scores[panel]["fields"].values():
                    controls = cell["controls"]
                    self.assertEqual(controls["solver"]["strict"], 1152)
                    for name in ("identity", "constant", "blind", "shifted"):
                        self.assertEqual(controls[name]["strict"], 0)
            fresh = scores["fresh"]
            loop = fresh["reuse"]["30"]
            self.assertEqual(loop["free"]["omitted"]["membership"]["strict"], paths[i])
            self.assertEqual(loop["shift"]["omitted"]["exact"], 0)
            self.assertEqual(fresh["native"]["cells"]["omitted"]["membership"]["strict"], 0)

    def test_ninth_interval(self):
        self.check_interval(
            39936, "4e0835a923cfb6e92b28c608b4702ac1d45a3a5c2080a995d224bcb0deef57f6",
            ((968, 944), (1005, 1028), (1054, 1067)), (574, 576, 576))

    def test_interval_43008(self):
        self.check_interval(
            43008, "3a79f5fa0599463b1cc649dea75e03874974c41327a44a1f55299ef93440316d",
            ((642, 624), (712, 675), (1054, 1062)), (576, 504, 571))

    def test_interval_46080(self):
        self.check_interval(
            46080, "be9a9a4b6f7e2abe0a85c1941ee0d35b7cd70793d8c50e67dc421ae570e7f0fe",
            ((635, 631), (710, 675), (1051, 1061)), (568, 575, 576))

    def test_interval_49152(self):
        self.check_interval(
            49152, "9a9d0e58e10afc43413a86d68b94e79f31c421577ec0567b49e82359da66e763",
            ((1025, 1052), (1049, 1072), (1042, 1071)), (571, 576, 576))
