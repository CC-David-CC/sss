import unittest

import torch

from sss.suites.ascii_school.move_dialogue import VOCAB, WORDS, KINDS, source
from .move_dialogue import exact, generate, losses, measure
from .story_dialogue import TextModel


class Dialogue(unittest.TestCase):
    def test_feedback_uses_own_outputs(self):
        train, dev, _ = source()
        net = TextModel(True, [3, 4, len(WORDS)], 32, 64, 4, 2).eval()
        data = torch.tensor(train[:8])
        alt = data.clone()
        alt[:, 40:45] = VOCAB["?"]
        alt[:, 49:] = VOCAB["?"]
        with torch.no_grad():
            out = generate(net, data, 62)
            self.assertTrue(torch.equal(out, generate(net, alt, 62)))
            self.assertTrue(torch.equal((out[:, 40:45] == data[:, 40:45]).all(1), exact(net, data)[0]))
        loss, why = losses(net, data)
        loss_alt, other = losses(net, alt)
        self.assertTrue(torch.isfinite(loss+why+other+loss_alt))
        alt[:, 40:45] = data[:, 40:45]
        self.assertEqual(loss.item(), losses(net, alt)[0].item())
        for packet in (False, True):
            net.packet = packet
            row = measure(net, data, torch.tensor(dev[:2]), "cpu", True)
            self.assertEqual(row["controls"]["no_facts"], [0, 0])
            self.assertLessEqual(row["joint"]["items"], len(KINDS)*2)
