from copy import deepcopy
from pathlib import Path
import unittest

from tools.residual.reader_context_interventions import observations, render, report, validate

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


def fake():
    empty = dict(exact=0, symbol=0, stop=96, first=0, second=0)
    key_a, key_b = dict(empty, first=96), dict(empty, second=96)
    correct = dict(empty, exact=96, symbol=96)
    switch = dict(follows=96, changed=96)
    fixed = dict(follows=0, changed=0)
    view = dict(pairs=dict(aa=key_a, ab=key_b, ba=key_a, bb=key_b, isolated=correct,
                           without_answer=correct, answer_only=key_a), isolated_flips=0,
                changes=dict(shown_a=switch, shown_b=switch, key_a=fixed, key_b=fixed, valid=switch),
                seven=dict(original=key_a, reversed=key_a, tracks_first=switch,
                           tracks_last=dict(follows=0, changed=96)))
    row = dict(model="00"*32, probes={"none": correct, "related1": key_a, "related7": key_a,
                                     "unrelated1": key_a, "unrelated7": key_a})
    parent = dict(design=dict(seed=7612, cell="grouped-single"), rows=[row], checkpoint="ab"*32)
    record = dict(schema="sss.reader-context-intervention.v1", seed=7612, cell="grouped-single",
                  checkpoint="ab"*32, model="00"*32, runtime_s=3., peak_allocated_B=1024,
                  peak_reserved_B=2048, results=dict(n=96, alone=96, related=view, unrelated=view))
    return parent, deepcopy(record)


class Interventions(unittest.TestCase):
    def test_display_copy(self):
        parent, z = fake()
        grid = {(7612, "grouped-single"): parent}
        text = report(grid, [z])
        self.assertIn("|96|96|0|0|96|0|", text)
        self.assertIn("|96 / 96|96 / 96|96 / 96|0 / 0|0 / 0|", text)
        self.assertIn("|0|0|96|96|0|", text)
        for rows in ([], [z, z], [dict(z, seed=7613)]):
            with self.assertRaises(ValueError):
                observations(grid, rows)

    def test_mismatches(self):
        p, z = fake()
        for change in (dict(cell="mixed-open8"), dict(runtime_s=float("nan")),
                       dict(model="11"*32), dict(raw="forbidden"), dict(checkpoint="aa"*32)):
            with self.assertRaises(ValueError):
                validate(dict(z, **change), p)
        for obj, field, value in (("isolated", "second", 1), ("aa", "first", 95), ("bb", "exact", 1)):
            bad = deepcopy(z)
            bad["results"]["related"]["pairs"][obj][field] = value
            with self.assertRaises(ValueError):
                validate(bad, p)
        z["results"]["related"]["seven"]["tracks_last"]["changed"] = 3
        with self.assertRaises(ValueError):
            validate(z, p)

    def test_published(self):
        for folder in ROOT.glob("interventions-rtx-*"):
            if folder.is_dir():
                render(folder)
