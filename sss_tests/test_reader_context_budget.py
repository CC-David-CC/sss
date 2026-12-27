"""Cross-study accounting and matched question controls."""

from copy import deepcopy
from math import log
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from tools.residual.reader_context_budget import (
    DEPTHS, DIRECT, HIDDEN, N, PANELS, ROOT, SEEDS, TABLES, budget,
    breakdown, combine, comparison, cost, curves, load_studies, measures, rate, render, report, selector_clock, standalone,
)


def example():
    """An artificial ledger for the report only. No model or real scores."""
    out = {}
    for s in SEEDS:
        for c in DIRECT:
            probes = {f"related{i}" if i else "none": {"exact": 96-i} for i in DEPTHS}
            counts = dict(exact=96, row=800, row_and_exact=72, count=1152,
                          distinct=1, key=970, relation=863, symbol_nll=log(12),
                          answers=dict(kept=0, gained=96, lost=96, neither=960))
            rows = [dict(step=0, fresh=dict(exact=0)), dict(step=9216, fresh=dict(exact=96)),
                    dict(step=12288, fresh=counts, train_s=300., probes=probes)]
            data = {"rows": rows, "checkpoint": str(s)}
            if c in HIDDEN:
                data["design"] = {"cue": {"trials": "same-targets"}}
                scores = {str(i): dict(strict=i) for i in DEPTHS}
                scores.update({f"other{i}": dict(strict=2*i) for i in DEPTHS[1:]})
                scores["7"]["vs_one"] = dict(kept=1, gained=6, lost=0)
                scores["other7"]["vs_one"] = dict(kept=1, gained=13, lost=0)
                data["rows"][-1]["cue"] = scores
            out[s, c] = data
        panels = {}
        for name in PANELS:
            d = {str(i): dict(seconds=1., answer=dict(uvw=TABLES if i else 0),
                              rule=dict(uvw=TABLES if i else 0), both=TABLES if i else 0) for i in DEPTHS}
            for n in DEPTHS[2:]:
                d[str(n)]["one"] = dict(kept=TABLES, gained=0, lost=0)
            panels[name] = d
        out[s, "choice"] = dict(panels=panels, trials="same-targets", checkpoint=str(s))
    return out


class Budget(unittest.TestCase):
    def test_packed_and_separate_work(self):
        for k in DEPTHS:
            pos, short, long, split, packed = cost(k)
            self.assertEqual(pos, 100*(2*k+2))
            self.assertEqual(long, 2*8*8*(100*(1+k))**2)
            self.assertEqual(long, short*(1+k))
            self.assertEqual(packed-split, 256*(long-short))
        for mode, index, work in ((True, 2, 4), (False, 1, 3)):
            self.assertEqual(cost(7)[index], budget(2, mode)["score_entries"])
            self.assertEqual(cost(7)[work], budget(2, mode)["forward_matmul_flop"])
        self.assertEqual(rate(1, 1), rate(4, 7))
        for bad in (-1, 8, True, 1.):
            with self.assertRaises(ValueError):
                cost(bad)

    def test_same_reference_only(self):
        direct, hidden, training = measures(example())
        self.assertIn("|Pairs|2400|2184|288|0|900.0|0.000|", training)
        self.assertIn("|96|96|0|96|96|300.0|0.000|", "\n".join(training))
        self.assertEqual(curves(direct, hidden)[0][1], [288-3*k for k in DEPTHS])
        self.assertEqual(curves(direct, hidden)[-1][1], [0]+[N]*7)
        rows = "\n".join(comparison(hidden))
        self.assertIn("|same|1|7|1|6|0|+6|", rows)
        self.assertIn("|other|2|14|—|—|—|+12|", rows)
        hidden[7612, "choice", "same"][1]["lost"] = 1
        with self.assertRaisesRegex(ValueError, "Different paired"):
            comparison(hidden)

    def test_reject_partial_or_incompatible(self):
        g = example()
        for mutate in (lambda x: x.pop((7613, "choice")),
                       lambda x: x[7614, "grouped-single"]["rows"][-1].update(train_s=0),
                       lambda x: x[7612, "local-explicit"]["rows"][-2].update(step=8192),
                       lambda x: x[7612, "choice"].update(trials="other"),
                       lambda x: x[7614, "choice"].update(checkpoint="other")):
            bad = deepcopy(g)
            mutate(bad)
            with self.assertRaises(ValueError):
                measures(bad)
        for rows in ({7612: [0]*8}, dict.fromkeys(SEEDS, [1]*6),
                     dict.fromkeys(SEEDS, [True]*8), dict.fromkeys(SEEDS, [49]*8)):
            with self.assertRaises(ValueError):
                combine(rows, 48)

    def test_selection_rate(self):
        g = example()
        item = g[7614, "choice"]["panels"]["same"]["2"]
        item.update(seconds=4., answer=dict(uvw=38), one=dict(kept=38, lost=10, gained=0))
        self.assertIn("|same|2|48|48|38|134|0|10|6.000|22.33|", selector_clock(g))
        item["one"]["lost"] = 0
        with self.assertRaisesRegex(ValueError, "Mismatched"):
            selector_clock(g)
        for bad in (0., True, -1., float("nan")):
            item["seconds"] = bad
            with self.assertRaisesRegex(ValueError, "selection clock"):
                selector_clock(g)

    def test_standalone(self):
        g = example()
        self.assertIn("|970|863|800|72|1|96|+0.00|+0.0000|", "\n".join(standalone(g)))
        # Correctly scoring the key and the instruction implies scoring the row.
        for name, value in [("row", 680), ("row_and_exact", 97), ("count", 96)]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "census"):
                broken = deepcopy(g)
                broken[7612, "local-latent"]["rows"][-1]["fresh"][name] = value
                standalone(broken)

    def test_joint_count(self):
        g = example()
        item = g[7614, "choice"]["panels"]["same"]["3"]
        item.update(rule=dict(uvw=20), answer=dict(uvw=31), both=12)
        self.assertIn("|same|3|108|8|19|9|8/116|", breakdown(g))
        for seed in SEEDS:
            g[seed, "choice"]["panels"]["other"]["1"].update(rule=dict(uvw=0), both=0)
        self.assertIn("|other|1|0|0|144|0|—|", breakdown(g))
        for bad in (0, 2, True, 21, 48, 3.0):
            item.update(both=bad)
            with self.assertRaisesRegex(ValueError, "Impossible joint"):
                breakdown(g)

    def test_offline(self):
        pages = report(*measures(example()))
        self.assertIn("288 of 288 correctly alone and 285", pages["README.md"])
        self.assertIn("144, 144 and 144 of 144", pages["README.md"])
        doc = ElementTree.fromstring(pages["examples.svg"])
        self.assertEqual(sum(el.tag.endswith("}title") for el in doc.iter()), 97)
        count = None
        for line in pages["README.md"].splitlines():
            if line.startswith("|"):
                count = count or line.count("|")
                self.assertEqual(line.count("|"), count)
            else:
                count = None
        with TemporaryDirectory() as d:
            f = Path(d)/"new"
            render(f, pages, False)
            render(f, pages, True)
            with self.assertRaises(FileExistsError):
                render(f, pages, False)
            (f/"examples.svg").write_text("changed")
            with self.assertRaisesRegex(ValueError, "Mismatch"):
                render(f, pages, True)

    def test_published(self):
        render(ROOT/"context-budget-12288", report(*load_studies()), True)
