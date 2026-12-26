import tempfile
import unittest
from pathlib import Path

from sss.suites.episodic_memory.algebra import MODES
from sss.suites.episodic_memory.game import lessons
from sss.suites.episodic_memory.lexicon import packed
from sss.suites.episodic_memory.worlds import world
from tools.residual.memory_roles import CALL, EXECUTE, operators, panel, shard, signature
from tools.residual.prepare_memory import build


class ReadRoles(unittest.TestCase):
    def test_encodings_and_repeated_operations(self):
        for mode in MODES:
            table = operators(mode)
            for split in ("practice", "composition", "combined"):
                for t in lessons(world(split, 0)):
                    row = packed(t, mode)
                    self.assertEqual(signature(row, table), tuple(a.op for a, _ in t.steps))
                    for extra in (CALL, EXECUTE):
                        with self.assertRaises(ValueError):
                            signature(row+[extra], table)
        comp = panel("composition")
        self.assertEqual(comp[("link", "link")], 8)
        self.assertEqual(comp[("nested",)], 3)
        self.assertEqual(sum(comp.values()), 32)

    def test_checked_stream(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"data"
            build(path, 0, 128)
            expected = panel("practice")
            for mode in MODES:
                table = operators(mode)
                self.assertEqual(shard(path, mode, 0, 128, table), expected)
                with self.assertRaises(ValueError):
                    shard(path, mode, 16, 128, table)
                with (path/mode).open("r+b") as f:
                    f.write(b"xx")
                with self.assertRaises(ValueError):
                    shard(path, mode, 0, 128, table)
