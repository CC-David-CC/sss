"""Check edit and transition labels when exporting the route intervention tables."""

import unittest

from tools.residual.reader_route_tables import (
    CONDITIONS, CONTRASTS, EDITS, NAMES, program_rows, transitions,
)


class RouteTables(unittest.TestCase):
    def test_program_and_edit_order(self):
        cells = {}
        for i, pair in enumerate(CONDITIONS):
            cells["_".join(pair)] = {
                p: dict(first=576, second=400, joint=400, exact_joint=100, exact=101, stop=575,
                        strict=1, followed_swap=2, margin=i-10.,
                        edits={e: dict(both=j, flips=k) for k, e in enumerate(EDITS)})
                for j, p in enumerate(NAMES)}
        rows = list(program_rows(dict(calls=4608, cells=cells)))
        self.assertEqual(len(rows), 60)
        for row in rows:
            self.assertEqual(row["n"], 576)
            self.assertEqual(row["margin"], CONDITIONS.index(tuple(row["condition"].split("_")))-10)
            for k, edit in enumerate(EDITS):
                self.assertEqual(row[edit+"_both"], NAMES.index(row["program"]))
                self.assertEqual(row[edit+"_flips"], k)

    def test_transition_direction(self):
        changes = {label: {
            p: dict(exact=dict(kept=100, lost=i, gained=42),
                    strict=dict(kept=10, lost=j, gained=4))
            for j, p in enumerate(NAMES)} for i, label in enumerate(CONTRASTS)}
        rows = list(transitions(dict(changes=changes)))
        self.assertEqual(len(rows), 88)
        for row in rows:
            label = row["source"]+"_to_"+row["target"]
            self.assertEqual(row["exact_lost"], list(CONTRASTS).index(label))
            self.assertEqual(row["strict_lost"], NAMES.index(row["program"]))
            self.assertEqual((row["exact_gained"], row["strict_gained"]), (42, 4))
