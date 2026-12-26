import unittest

from sss.suites.ascii_school.reader_routing import EDITS, cases, route
from .dnpa_probe import identity
from .reader_routing import admission, evaluate, learn
from .structured_teaching import Learner


class TestWiring(unittest.TestCase):
    def test_reader_frozen(self):
        panel = cases()[:8]
        entries = [g[k][1] for g in panel for k in EDITS]
        paths = route(panel, [0, 1, 1, 0])
        for packet in (True, False):
            net = Learner(packet, 32, 64, 4, 4).eval()
            with self.assertRaises(ValueError):
                evaluate(net, entries, paths, "cpu")
            net.requires_grad_(False)
            pin = identity(net)
            result = evaluate(net, entries, paths, "cpu")
            self.assertEqual(result["oracle"]["route"], len(entries))
            self.assertEqual(result["reverse"]["route"], 0)
            self.assertEqual(result["left"]["route"], len(entries)//2)
            self.assertEqual(result["oracle"]["stages"], result["learned"]["stages"])
            self.assertEqual(identity(net), pin)
            self.assertFalse(net.token._forward_hooks)

    def test_learning(self):
        a, b = learn(7410), learn(7410)
        self.assertEqual(a["hash"], b["hash"])
        self.assertEqual(a["params"], 82)
        self.assertLess(a["last"], a["first"])
        self.assertEqual(a["table"], [0, 1, 1, 0])

    def test_intersection(self):
        def point(t, mask):
            return dict(step=t, confirmation=dict(pairs=dict(groups=mask, stages=[dict(strict=sum(mask), exact=192)],
                        patches=dict(mask=dict(strict=0), exchange=dict(strict=0)))))
        d = dict(seed=7411, initial="a", cell="packet_on")
        a = [1]*183+[0]*9
        b = [0]*9+[1]*183
        positive = dict(design=dict(d, cell="packet_copy"), rows=[point(96, a)])
        run = dict(design=d, rows=[point(576, a), point(1152, b)])
        self.assertFalse(admission(run, positive)["eligible"])
        run["rows"][-1] = point(1152, a)
        self.assertTrue(admission(run, positive)["eligible"])
        run["rows"][-1]["confirmation"]["pairs"]["patches"]["mask"]["strict"] = 10
        self.assertFalse(admission(run, positive)["eligible"])
