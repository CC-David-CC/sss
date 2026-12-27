"""All cases here are synthetic. No private observations are needed."""

from copy import deepcopy
from itertools import product
from unittest import TestCase

from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, functions
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from tools.residual.learned import shift_match as study
from .test_composition_shift_reference import COMMUTE, DISTINCT


EPISODES = [((rows, rows[::-1]),) for rows in (COMMUTE, DISTINCT)]


class Sample(dict):
    pass


def choice(delta):
    row = Sample(ids="same", intervention=("unchanged", "shift")[delta], assisted=False)
    row.members, row.endings = {}, []
    hits = 0
    for i, ((table, _),) in enumerate(EPISODES):
        a, b = functions(table)
        for ops, key in product(PROGRAMS, KEYS):
            op = "".join("AB"[t] for t in ops)
            got = b[(a[key]+delta) % len(KEYS)]
            is_hit = a[b[key]] == got
            row.members[i, key, op, op] = {"endpoint": is_hit}
            hits += op == "BA" and is_hit
            row.endings.extend([(1, PAYLOAD+got, STOP)]+[None]*5)
    row["scores"] = {"BA": {"endpoint": hits}}
    return row


def manifest():
    return [dict(seed=s, panel=p, step=u, id=f"{i:064x}", sha256=f"{i+12:064x}")
            for i, (s, p, u) in enumerate(product(study.SEEDS, study.PANELS, study.READ))]


class PairedTest(TestCase):
    def test_exact_wrong_order(self):
        r = study.match(EPISODES, choice(0), choice(1))
        self.assertEqual(r["changed_ending"], 24)
        self.assertEqual(r["exact_turnover"], r["observed_turnover"])
        self.assertEqual(r["plain"]["same_ending"], 24)
        self.assertEqual(r["plain"]["exact_vs_observed"],
                         dict(both=12, left_only=0, right_only=0, neither=12))

    def test_counts_alone_are_not_identity(self):
        plain = choice(0)
        for t in (0, 1):
            gid = (t, 0, "BA", "BA")
            i = list(plain.members).index(gid)
            a, b = functions(EPISODES[t][0][0])
            plain.endings[6*i] = (1, PAYLOAD+(a[b[0]]+1-t) % 12, STOP)
            plain.members[gid]["endpoint"] = bool(t)
        self.assertEqual(plain["scores"]["BA"]["endpoint"], 12)
        r = study.match(EPISODES, plain, choice(1))
        self.assertEqual(r["plain"]["exact_vs_observed"],
                         dict(both=11, left_only=1, right_only=1, neither=11))
        self.assertEqual(r["plain"]["tables_with_hit_mismatch"], 2)
        self.assertEqual(r["plain"]["same_ending"], 22)

    def test_shifted_and_plain_must_be_paired(self):
        for k, v in (("intervention", "unchanged"), ("assisted", True), ("ids", "other")):
            other = choice(1)
            other[k] = v
            with self.assertRaises(ValueError):
                study.match(EPISODES, choice(0), other)
        other = choice(1)
        other.members = dict(reversed(list(other.members.items())))
        with self.assertRaises(ValueError):
            study.match(EPISODES, choice(0), other)

    def test_reject_score_changes(self):
        row = choice(0)
        row["scores"]["BA"]["endpoint"] -= 1
        with self.assertRaises(ValueError):
            study.match(EPISODES, row, choice(1))
        row = choice(0)
        row.members[0, 1, "BA", "BA"]["endpoint"] = False
        with self.assertRaises(ValueError):
            study.match(EPISODES, row, choice(1))
        row = choice(0)
        row.endings.pop()
        with self.assertRaises(ValueError):
            study.match(EPISODES, row, choice(1))

    def test_manifest_is_complete_and_disjoint(self):
        rows = manifest()
        self.assertEqual(len(study.indexed(rows[::-1])), 12)
        for bad in (rows[:-1], rows+rows[:1]):
            with self.assertRaises(ValueError):
                study.indexed(bad)
        for key, value in (("panel", "confirm"), ("step", 0), ("id", rows[-1]["id"]),
                           ("id", "../outside"), ("sha256", "not pinned")):
            bad = deepcopy(rows)
            bad[0][key] = value
            with self.assertRaises(ValueError):
                study.indexed(bad)
