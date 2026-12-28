"""CPU-only key rank fixtures. No study weights."""

from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class KeyDecode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        torch.manual_seed(103)

    def test_cpu_capture_follows_prompt_device(self):
        import torch
        from sss_integration.reader_key_decode import replay_inputs
        x = torch.empty((2, 99), dtype=torch.long, device="meta")
        captures = [torch.full((2, 4, 24), float(i)) for i in range(2)]
        rows = torch.arange(2)
        inputs = replay_inputs(x, captures, rows, rows.flip(0))
        self.assertTrue(all(t.device == x.device for t in inputs))
        self.assertEqual(inputs[0].shape, (2, 2, 4, 24))
        self.assertEqual([t.dtype for t in inputs], [torch.float32, torch.long, torch.long])
        self.assertTrue(all(t.device.type == "cpu" for t in captures))

    def test_type_identity_and_ties(self):
        import torch
        from sss_integration.reader_key_decode import statistics
        from sss.suites.ascii_school.structured_teaching import STOP
        y = torch.arange(12)
        scores = torch.zeros(12, 32)
        scores[y, y] = 2
        scores[:, 14] = 4
        scores[0, 1] = 2
        scores[1, 14] = 2
        scores[3, 2] = 3
        stop = torch.full_like(y, STOP)
        full = torch.stack((scores.argmax(1), stop), 1)
        stop[3] = 14
        keys = torch.stack((scores[:, :12].argmax(1), stop), 1)
        item = dict(logits=scores, rank=y, full=full, keys=keys)
        r = statistics(item, y, y)
        self.assertEqual((r["key_ties"], r["type_ties"], r["fixed"]), (1, 1, 1))
        self.assertEqual((r["full"]["exact"], r["keys"]["exact"], r["keys"]["stop"]), (1, 11, 11))
        self.assertEqual((r["shifted"], r["shifted_stopped"]), (1, 0))
        self.assertAlmostEqual(r["identity_margin"], 19/12)
        self.assertAlmostEqual(r["type_margin"], -21/12)
        with self.assertRaises(ValueError):
            statistics(item, torch.zeros_like(y), y)
        scores[0, 4] = float("nan")
        with self.assertRaises(ValueError):
            statistics(item, y, y)

    def test_regenerate_after_new_symbol(self):
        import torch
        from sss.suites.ascii_school.reader_key_rank import census
        from sss.suites.ascii_school.reader_substeps import panels
        from sss_integration.reader_compose import Composer, encode
        from sss_integration.reader_key_decode import decode
        from sss_integration.dnpa_probe import identity
        net = Composer(True, 32, 64, 4, 8).eval()
        initial = identity(net)
        reqs, _ = census(panels()["practice"][:1])
        batch, right, wrong = zip(*reqs[:32])
        x = encode(batch, "cpu")[0]
        x[:, -1] = 30
        seen = []

        def capture(module, args, kwargs):
            if "previous" in kwargs:
                seen.append(kwargs["previous"].clone())

        hook = net.register_forward_pre_hook(capture, with_kwargs=True)
        try:
            states = decode(net, x, torch.tensor(right), torch.tensor(wrong))
        finally:
            hook.remove()
        self.assertEqual(len(seen), 7)
        self.assertTrue(torch.equal(seen[0], seen[1]))
        self.assertTrue(bool((seen[1] != seen[2]).any()))
        for i, arm in enumerate(("self", "row", "wrong")):
            self.assertTrue(torch.equal(seen[1+2*i], states[arm]["full"][:, 0]))
            self.assertTrue(torch.equal(seen[2+2*i], states[arm]["keys"][:, 0]))
        self.assertEqual(identity(net), initial)
        self.assertNotIn("packets", vars(net.layers[3]))
        with self.assertRaises(ValueError):
            decode(net, x, torch.tensor(right), torch.tensor(right))
