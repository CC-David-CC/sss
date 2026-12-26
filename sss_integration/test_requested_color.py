import unittest
import torch

from sss.suites.ascii_school.requested_color import COLORS, TOTALS, questions, schedule
from sss.suites.ascii_school.evidence_numbers import panels
from sss.suites.ascii_school.move_dialogue import WORDS, VOCAB
from .evidence_numbers import Reader, prepare_colors, color_report
from .story_dialogue import TextModel
from .story_dialogue_corpus import EOD


class Color(unittest.TestCase):
    def test_crossed_color_questions(self):
        rows = questions()
        self.assertEqual(len(rows), 144)
        for i in range(48):
            group = rows[3*i:3*i+3]
            self.assertEqual(len({r["rows"] for r in group}), 1)
            self.assertEqual([r["color"] for r in group], list(COLORS))
            self.assertEqual(tuple(sorted(r["answer"] for r in group)), TOTALS[i % 3])
            self.assertTrue(all(r["support"] == i % 4 for r in group))

    def test_color_matters_only_in_read_pass(self):
        order = [[[0, 1, 2, 3], [384, 385, 386, 387]]]*3
        self.assertEqual(sorted(v[0] for v in schedule(order, 7310)), [0, 1, 2])
        words = WORDS+[EOD]+"has balls gets more gives away red blue green how many".split()
        vocab = {s.encode(): i for i, s in enumerate(dict.fromkeys(words))}
        val, _, p, a, _ = prepare_colors(panels()[0], order, 7310, vocab, "cpu")
        self.assertEqual(p.shape, (384, 3, 5))
        self.assertEqual(a.shape, (384, 3, 3))
        self.assertTrue(torch.equal(val[0][::3], val[0][2::3]))
        self.assertFalse(torch.equal(val[1][::3], val[1][2::3]))
        net = Reader(TextModel(True, [VOCAB["."], VOCAB["?"]], 32, 64, 4, 2))
        self.assertEqual(color_report(net, val, "cpu")["fixed"]["groups"], 0)
