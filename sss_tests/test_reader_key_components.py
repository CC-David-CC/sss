"""Check stopped components against same-start caller overlaps."""

from copy import deepcopy
from itertools import combinations
import unittest
from xml.etree import ElementTree

from tools.residual.reader_key_components import (
    ARMS, EVENTS, N, PANELS, SEEDS, STEPS, components, figure, partition,
)


def fixture():
    # Two starts succeed on both calls. One more passes only the first,
    # and two more would pass the second if given the true key.
    sets = {k: {1, 2} for k in ARMS}
    sets.update(true={1, 2, 3, 4}, toggled={4}, swap=set())
    arms = {k: dict(first=len(v)+int(k == "self_keys"), both=len(v), path_strict=len(v-{2}))
            for k, v in sets.items()}
    arms["true"]["first"] = N
    changes = {}
    for a, b in combinations(ARMS, 2):
        both = sets[a] & sets[b]
        changes[a+"_to_"+b] = {e: dict(kept=len(both-({2} if e == "strict" else set()))) for e in EVENTS}
    return dict(arms=arms, changes=changes)


class KeyComponents(unittest.TestCase):
    def test_second_at_true_key_is_independent(self):
        row = next(r for r in components(fixture()) if r["arm"] == "self_keys")
        self.assertEqual(row, dict(arm="self_keys", first=3, second_at_true=4, both=2,
                                   first_only=1, second_only=2, neither=N-5,
                                   complete_group=1, original_lost_on_edits=1))
        self.assertEqual(partition(N, 0, 0)["first_only"], N)
        for counts in ((N, 1, 0), (1, 2, 2), (3, 2, -1), (0, 0, True)):
            with self.assertRaises(ValueError):
                partition(*counts)

    def test_invalid_overlap_even_if_marginal_counts_match(self):
        for event in EVENTS:
            for pair in ("self_keys_to_true", "self_full_to_self_keys", "self_keys_to_toggled"):
                p = fixture()
                p["changes"][pair][event]["kept"] ^= 1
                with self.subTest(event=event, pair=pair), self.assertRaises(ValueError):
                    list(components(p))

    def test_chart_scope_and_totals(self):
        cells = [dict(panel=panel, seed=seed, step=step, program="BA", **r)
                 for panel in PANELS for seed in SEEDS for step in STEPS for r in components(fixture())]
        xml = ElementTree.fromstring(figure(cells))
        bars = xml.findall(".//{*}rect")[5:]
        self.assertEqual(len(bars), 48)
        for j in range(0, len(bars), 4):
            self.assertEqual(sum(float(r.attrib["width"]) for r in bars[j:j+4]), 432)
        changed = deepcopy(cells)
        selected = next(r for r in changed if r["arm"] == "self_keys")
        selected["second_only"] = 0
        for bad in (changed, cells[8:], cells+cells[:8]):
            with self.assertRaises(ValueError):
                figure(bad)
