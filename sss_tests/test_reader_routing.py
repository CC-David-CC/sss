import unittest

from sss.suites.ascii_school.reader_routing import EDITS, cases, practice, route, synthesize
from sss.suites.ascii_school.reader_transfer import panel


class Routing(unittest.TestCase):
    def test_synthesizer(self):
        self.assertEqual(synthesize(practice()), (0, 1, 1, 0))
        for bad in (practice()[:-1], practice()+[((1, 1), 1)]):
            with self.assertRaises(ValueError):
                synthesize(bad)

    def test_never_seen_together(self):
        seen = {e.tokens() for e in panel("practice")}
        for split in ("validation", "confirmation"):
            seen.update(item.tokens() for group in panel(split) for item in group.values())
        groups = cases()
        self.assertEqual(len(groups), 192)
        self.assertTrue(seen.isdisjoint(e.tokens() for g in groups for _, e in g.values()))
        for k in EDITS:
            self.assertEqual(len({(bits, item.tokens()) for bits, item in (g[k] for g in groups)}), 192)
        paths = route(groups, (1, 0, 0, 1))
        self.assertEqual(paths["oracle"], paths["synthesis"])
        self.assertEqual(paths["reverse"], paths["learned"])
        self.assertEqual(paths["oracle"], [g[k][1].query[0] for g in groups for k in EDITS])
        for j in range(len(EDITS)):
            self.assertEqual(sum(paths["random"][j::8]), 96)
            self.assertEqual(sum(paths["oracle"][j::8]), 96)
