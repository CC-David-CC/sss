import unittest

from .moe_storage import GIB, placements


class Storage(unittest.TestCase):
    def test_separate(self):
        r = {
            "net0_bytes": 5 * GIB,
            "net1_bytes": 5 * GIB,
            "moment_bytes": 20 * GIB,
            "checkpoint_tensor_bytes": 30 * GIB,
        }
        free = [57 * GIB, 12 * GIB, 12 * GIB]
        self.assertFalse(list(placements(r, free)))
        candidates = list(placements(r, free, flexible=True))
        self.assertTrue(candidates)
        for order, left in candidates:
            self.assertGreaterEqual(min(left), 6 * GIB)
            self.assertEqual(sum(free) - sum(left), 60 * GIB + 6 * 64 * 1024**2)
        self.assertFalse(list(placements(r, [66 * GIB, 6 * GIB, 6 * GIB])))
        self.assertTrue(list(placements(r, [67 * GIB, 6 * GIB, 6 * GIB])))
