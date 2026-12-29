"""Controls on the real two-call census with deterministic, artificial replies."""

from copy import deepcopy
import json
import unittest

from sss.suites.ascii_school.reader_key_rank import census
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from tools.residual.reader_recode import (
    EDITS, METRICS, N, NAMES, RULES, decode, measure, prompts, route,
)
from tools.residual.reader_recode_checks import same, verify_panel


def perfect(n=N):
    def op():
        x = dict(exact=n, in_range=N, stop=N)
        return dict(value=dict(x, symbol=n), self=dict(full=dict(x, correct=n)))
    def path():
        return dict(n=N, first=n, valid=n, both=n, path_strict=n, exact=n, final_only=0,
                    edits={k: dict(path_both=n) for k in EDITS})
    return dict(operations=dict(A=op(), B=op()),
                programs={name: dict(arms=dict(self_full=path(), value=path(), true=path()))
                          for name in NAMES})


def artificial(pairs, generator):
    singles, _ = census(pairs)
    def stream(field):
        out = []
        for req, *_ in singles:
            gold = req.answer()-PAYLOAD
            key = generator("AB"[req.ops[0]], field, gold, req)
            if key is None:
                out.append((31, STOP))
            else:
                out.append((key+(PAYLOAD if field == "V" else 0), STOP))
        return out
    return stream("K"), stream("V")


class Caller(unittest.TestCase):
    def test_field_range_and_stop(self):
        for k in range(12):
            self.assertEqual(decode("V", (k+14, STOP)), k)
            self.assertEqual(decode("K", (k, STOP)), k)
            self.assertIsNone(decode("K", (k+14, STOP)))
            self.assertIsNone(decode("V", (k, STOP)))
            self.assertIsNone(decode("K", (k, 0)))
            self.assertIsNone(decode("V", (k+14, 26)))
        for value in (12, 13, 26, 27, 31):
            self.assertIsNone(decode("V", (value, STOP)))
            self.assertIsNone(decode("K", (value, STOP)))
        for bad in (False, -1, 32, 3.5):
            with self.assertRaises(ValueError):
                decode("K", (bad, STOP))

    def test_invalid_never_reads_and_wrong_valid_is_used(self):
        self.assertEqual(route([None], [], 0, 500), (None, None, None))
        self.assertEqual(route([5], list(range(20)), 0, 12), (5, 17, 16))
        with self.assertRaisesRegex(ValueError, "handoff"):
            route([12], list(range(40)), 0, 0)

    def test_position_and_tag_policies(self):
        self.assertEqual(prompts("KV", (0, 0)), "KV")
        self.assertEqual(prompts("target_tags", (1, 0)), "KV")
        self.assertEqual(prompts("swap_tags", (1, 0)), "VK")
        self.assertEqual(prompts("target_tags", (0, 0)), "VV")
        self.assertEqual(prompts("swap_tags", (0, 0)), "KK")
        with self.assertRaises(ValueError):
            prompts("KV", (0,))


class Measured(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = panels()["fresh"][:8]
        cls.correct = artificial(cls.pairs, lambda op, field, y, req: y)
        cls.base, cls.flags = measure(cls.pairs, *cls.correct)

    def response(self, fn):
        return measure(self.pairs, *artificial(self.pairs, fn))[0]["BA"]

    def test_every_correct_path_and_no_wrong_control_match(self):
        ref = perfect()
        self.assertEqual(self.flags, (bytes([1])*N,)*2)
        self.assertEqual(verify_panel(json.loads(json.dumps(self.base)), ref), self.base)
        for name, group in self.base.items():
            self.assertIn(name, NAMES)
            self.assertEqual(same(group["paired"], "path_strict", *RULES), N)
            for row in group["scores"].values():
                self.assertEqual((row["first"], row["true"], row["true_strict"]), (N, N, N))
                self.assertEqual((row["wrong"], row["toggle"], row["final_only"]), (0, 0, 0))

    def test_teaching_the_swapped_fields_is_useful_on_its_own_terms(self):
        def swapped(op, field, gold, req):
            return gold if (op == "B") == (field == "V") else None
        row = self.response(swapped)
        self.assertEqual(row["scores"]["KV"]["both"], 0)
        self.assertEqual(row["scores"]["VK"]["both"], N)
        self.assertEqual(row["scores"]["VK"]["path_strict"], 0)
        self.assertEqual(row["scores"]["swap_tags"]["path_strict"], N)
        self.assertEqual(row["scores"]["target_tags"]["both"], 0)

    def test_first_step_is_separate_from_first_instruction_edit(self):
        self.assertEqual(len(set(METRICS)), len(METRICS))
        row = self.response(lambda op, field, gold, q: gold if op == "B" else None)
        self.assertEqual(row["scores"]["KV"]["first"], N)
        self.assertEqual(row["scores"]["KV"]["edit_first"], 0)

    def test_bad_first_stop_never_counted(self):
        k, v = deepcopy(self.correct)
        k = [(x, 0) for x, _ in k]
        out, flags = measure(self.pairs, k, v)
        self.assertEqual(flags, (bytes(N), bytes(N)))
        self.assertEqual(out["BA"]["scores"]["KV"]["valid"], 0)
        self.assertEqual(out["BA"]["scores"]["VK"]["first"], N)
        self.assertEqual(out["BA"]["scores"]["VK"]["both"], 0)
        self.assertEqual(out["BA"]["scores"]["VV"]["both"], N)

    def test_toggle_can_repair_a_wrong_first_result(self):
        row = self.response(lambda op, field, gold, req: gold ^ int(op == "B"))["scores"]["KV"]
        self.assertEqual((row["both"], row["toggle"], row["kept_after_toggle"]), (0, N, 0))

    def test_lucky_final_never_passes(self):
        def cancel(op, field, gold, req):
            if op == "B":
                return gold ^ 1
            other = type(req)(req.table, req.key ^ 1, req.ops)
            return other.answer()-PAYLOAD
        r = self.response(cancel)["scores"]["VK"]
        self.assertEqual((r["exact"], r["final_only"], r["both"]), (N, N, 0))
        self.assertEqual((r["true"], r["wrong"]), (0, N))

    def test_constant_key_hits_one_in_twelve(self):
        g = self.response(lambda op, field, gold, req: 0 if op == "B" else gold)
        self.assertEqual(g["scores"]["KV"]["both"], 8)
        self.assertEqual(g["scores"]["KV"]["path_strict"], 0)

    def test_reject_damaged_histogram_controls_and_reference(self):
        changes = (lambda r: r["paired"][0].__setitem__(1, 0),
                   lambda r: r["paired"].append([63, 63, 1]),
                   lambda r: r["scores"]["KV"].update(first=False),
                   lambda r: r["scores"]["VK"].update(kept_after_toggle=9),
                   lambda r: r["scores"]["KK"].update(edit_order=0),
                   lambda r: r.update(logits=[]))
        for update in changes:
            out = deepcopy(self.base)
            update(out["BA"])
            with self.assertRaises(ValueError):
                verify_panel(out, perfect())
        ref = perfect()
        ref["programs"]["AB"]["arms"]["value"]["edits"]["order"]["path_both"] -= 1
        with self.assertRaisesRegex(ValueError, "path changed"):
            verify_panel(self.base, ref)

    def test_incomplete_bank(self):
        k, v = self.correct
        with self.assertRaises(ValueError):
            measure(self.pairs, k[:-1], v)
