import unittest

import torch

from sss.suites.ascii_school.reader_chain import calls, reference
from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .reader_chain import read
from .structured_teaching import Learner


class Frozen(unittest.TestCase):
    def test_batch_equivalence_and_identity(self):
        subset = dict(list(calls(panels()["validation"]).items())[:24])
        torch.manual_seed(7610)
        for packet in (False, True):
            net = Learner(packet, 32, 64, 4, 4)
            before = identity(net)
            with self.assertRaises(ValueError):
                read(net, subset)
            net.eval()
            single = read(net, subset, 1)
            free, helper, native, record = read(net, subset)
            self.assertEqual((free, helper, native), single[:3])
            self.assertEqual(len(record["stages"]), 2)
            self.assertEqual(record["malformed"], list(free.values()).count(None))
            gold = reference(subset)
            for name, mapping in (("helper", helper), ("native", native)):
                self.assertLessEqual(record["stages"][-1][name], sum(mapping[k] == y for k, y in gold.items()))
            self.assertEqual(identity(net), before)
