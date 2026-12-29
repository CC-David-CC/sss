"""Check complete comparisons, paired gains and failures of individual decision rules."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.suites.ascii_school.reader_substeps import panels
from sss_tests.test_reader_recode import artificial
from sss_tests.test_reader_recode_run import fixture
from tools.residual import reader_recode_tables as t
from tools.residual.reader_recode import N, measure


def table(pairs, arm):
    def reply(op, field, y, req):
        if arm == "sham" or ((op == "B") == (field == "K")) == (arm == "target"):
            return y
    return measure(pairs, *artificial(pairs, reply))[0]


class Crossed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sample = panels()["practice"][:8]
        cls.grid = {arm: table(sample, arm) for arm in t.ARMS}
        cls.cells = {k: cls.grid[k[1]] for k in t.DOMAIN}
        cls.out = t.tables(cls.cells)

    def test_role_success_and_crossing_on_originals_only(self):
        for row in self.out["crossing"]:
            self.assertEqual(row["original_crossed"], 1)
            self.assertEqual(row["original_interaction"], 2*N)
            self.assertEqual(row["strict_interaction"], 0)
            self.assertEqual(row["both_crossed"], 0)
        for row in self.out["decisions"]:
            self.assertEqual((row["original_pass"], row["strict_pass"]), (1, 0))
            self.assertEqual((row["target_tag_pass"], row["swap_tag_pass"]), (1, 1))

    def test_same_originals_and_recaptured_strict_groups(self):
        for row in self.out["tags"]:
            self.assertEqual((row["original"], row["gain"], row["loss"], row["shared"]),
                             (N, N, 0, 0))
            self.assertEqual(row["declines"], 0)
            self.assertEqual(row["original_declines"], 0)
            self.assertEqual(row["AA_original_gain"], N)
        for row in self.out["reuse"]:
            ok = row["arm"] == "sham" or row["rule"] == row["arm"]+"_tags"
            self.assertEqual((row["reliable"], row["repeated"]), (int(ok),)*2)

    def test_absent_other_role_caps_strict_paths(self):
        for arm, rule in t.LESSONS.items():
            v = t.neighbors(self.grid[arm], "BA", rule)
            self.assertEqual((v["first_change"], v["second_change"]), (0, 0))
            self.assertEqual((v["strict_cap"], v["forced_drop"], v["remaining_drop"]), (0, N, 0))
            v = t.neighbors(self.grid[arm], "BA", arm+"_tags")
            self.assertEqual((v["strict_cap"], v["forced_drop"]), (N, 0))
            bad = deepcopy(self.grid[arm])
            bad["BA"]["scores"][rule]["edit_alternative"] = 1
            with self.assertRaisesRegex(ValueError, "overlap"):
                t.neighbors(bad, "BA", rule)

    def test_unanimity_and_union_are_different(self):
        for row in self.out["coverage"]:
            self.assertEqual(row["strict_any_rule"], N)
            k = N if row["arm"] == "sham" else 0
            self.assertEqual((row["strict_any_fixed"], row["strict_all_rules"]), (k, k))
            self.assertEqual(row["original_any_fixed"], N)

    def test_no_selecting_one_reader_or_step(self):
        missing = self.cells.copy()
        del missing[t.DOMAIN[0]]
        with self.assertRaises(ValueError):
            t.tables(missing)
        changed = dict(self.cells)
        changed[t.SEEDS[0], "target", t.SPLITS[0], t.STEPS[-1]] = self.grid["swap"]
        result = t.tables(changed)
        self.assertEqual([r["original_wins"] for r in result["decisions"]], [6, 5])
        self.assertEqual([r["target_tag_pass"] for r in result["decisions"]], [1, 0])
        use = [r for r in result["reuse"] if r["arm"] == "target" and r["rule"] == "target_tags"]
        self.assertEqual([r["passes"] for r in use], [6, 5])
        self.assertEqual([r["repeated"] for r in use], [0, 0])

    def test_tie_or_missing_comparison_cannot_pass(self):
        original = dict(path_strict=87, exact=90, wrong=4, toggle=2)
        self.assertEqual(t.reusable([original]*6)["reliable"], 1)
        for update in (dict(path_strict=86), dict(wrong=90), dict(toggle=90)):
            row = t.reusable([original]*5+[dict(original, **update)])
            self.assertEqual((row["passes"], row["reliable"]), (5, 0))
        with self.assertRaises(ValueError):
            t.reusable([original]*5)

    def test_gain_direction_and_losses(self):
        group = self.grid["target"]["BA"]
        a = t.paired(group, "both", "KV", "VK")
        b = t.paired(group, "both", "VK", "KV")
        self.assertEqual((a["gain"], b["loss"], b["delta"]), (N, N, -N))
        for p in self.out["pairs"]:
            for k in ("original_", "strict_"):
                self.assertEqual(sum(p[k+j] for j in ("gain", "loss", "shared", "neither")), N)
                self.assertEqual(p[k+"gain"]-p[k+"loss"], p[k+"delta"])

    def test_interaction_alone_and_strict_alone_are_insufficient(self):
        grid = deepcopy(self.grid)
        grid["swap"] = deepcopy(self.grid["sham"])
        result = t.crossing(grid)
        self.assertEqual((result["original_interaction"], result["original_crossed"]), (N, 0))
        # Synthetic sign-only check. Unverified counts cannot enter the table builder.
        grid["target"]["BA"]["scores"]["KV"]["path_strict"] = 1
        grid["swap"]["BA"]["scores"]["KV"]["path_strict"] = N-1
        result = t.crossing(grid)
        self.assertEqual((result["strict_crossed"], result["both_crossed"]), (1, 0))


class Complete(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs, cls.reports = {}, {}
        from tools.residual.reader_recode_verify import join
        for seed in t.SEEDS:
            ref, parts = fixture(seed)
            cls.refs[seed] = ref
            cls.reports[seed] = join(parts, ref)

    def test_once_per_state_and_exact_sizes(self):
        out = t.build(self.reports, self.refs)
        self.assertEqual({k: len(v) for k, v in out.items()}, t.SIZES)
        self.assertEqual(sum(r["forward_batches"] for r in out["cost"]), 2160)
        self.assertTrue(all(r["peak_bytes"] == 100 for r in out["cost"]))
        self.assertTrue(all(r["repeated"] == 1 for r in out["reuse"]))
        self.assertTrue(all(r["original_pass"] == 0 for r in out["decisions"]))

    def test_wrong_source_and_partial(self):
        reports = dict(self.reports)
        reports[t.SEEDS[0]] = self.reports[t.SEEDS[1]]
        with self.assertRaises(ValueError):
            t.build(reports, self.refs)
        del reports[t.SEEDS[0]]
        with self.assertRaises(ValueError):
            t.build(reports, self.refs)

    def test_write_read_and_no_overwrite(self):
        out = t.build(self.reports, self.refs)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            stub = root/"recode-reuse.csv"
            stub.write_bytes(b"kept")
            with self.assertRaises(ValueError):
                t.emit(out, True, root)
            self.assertEqual(list(root.iterdir()), [stub])
            self.assertEqual(stub.read_bytes(), b"kept")
            stub.unlink()
            t.emit(out, True, root)
            t.emit(out, False, root)
            self.assertEqual(len(list(root.iterdir())), len(t.SIZES))
            stub.write_bytes(b"bad")
            with self.assertRaises(ValueError):
                t.emit(out, False, root)
