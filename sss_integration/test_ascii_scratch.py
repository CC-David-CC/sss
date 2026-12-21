import unittest, tempfile
from pathlib import Path
from tools.residual.scratch_receipt import aligned, pinned


class Scratch(unittest.TestCase):
    def test_match(self):
        ref = [
            dict(
                round=i,
                tokens=i * 200,
                selection="b" * 64,
                candidate="d" * 64,
                fresh_panel="7" * 64,
                qualified=False,
            )
            for i in range(1, 257)
        ]
        aligned(ref, ref, "a", "a")
        for k, v in [
            ("selection", "a" * 64),
            ("fresh_panel", "f" * 64),
            ("tokens", 0),
            ("round", 0),
            ("qualified", True),
            ("candidate", "oops"),
        ]:
            other = [dict(r) for r in ref]
            other[118][k] = v
            with self.assertRaises(ValueError):
                aligned(other, ref, "a", "a")
        with self.assertRaises(ValueError):
            aligned(ref, ref, "a", "b")
        with self.assertRaises(ValueError):
            aligned(ref[:-1], ref[:-1], "a", "a")

    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state"
            p.write_bytes(b"one")
            with self.assertRaises(ValueError):
                pinned(p)
            p.chmod(0o400)
            self.assertEqual(len(pinned(p)), 64)
            alias = p.with_name("other")
            alias.symlink_to(p)
            with self.assertRaises(ValueError):
                pinned(alias)
            alias.unlink()
            alias.hardlink_to(p)
            with self.assertRaises(ValueError):
                pinned(p)
