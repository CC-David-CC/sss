import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools.residual.capture_drop import capture, watch


class Capture(unittest.TestCase):
    def test_copy(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "4201"
            out = base / "out"
            out.mkdir()
            d = root / "r000003"
            d.mkdir(parents=True)
            (root / "head.json").write_text('{"slot":"slot1"}')
            data = {
                "scores": {
                    "ascii." + k: {"passed": 0}
                    for k in ("weather", "tool_box", "tool_pair")
                },
                "fresh": {str(i): ["weather", False] for i in range(8)},
                "row": {"round": 3},
            }
            (d / "assessment.json").write_text(json.dumps(data))
            src = root / "slot1.pt"
            src.write_bytes(b"checkpoint")
            side = root / "slot1.sha256"
            side.write_text(hashlib.sha256(src.read_bytes()).hexdigest() + "  slot1.pt")
            self.assertFalse(capture(root, out, 4))
            (root / "r000004").mkdir()
            log = base / "log"
            log.write_text('VERIFIED 4201 2\nMETRIC {"round":3}\nDONE 4203 4\n')
            with (
                patch("tools.residual.capture_drop.capacity", return_value=False),
                self.assertRaises(RuntimeError),
            ):
                watch(base, log, out)
            with patch("tools.residual.capture_drop.capacity", return_value=True):
                watch(base, log, out)
            dst = out / "sealed" / src.name
            self.assertFalse(src.samefile(dst))
            src.write_bytes(b"changed")
            self.assertEqual(dst.read_bytes(), b"checkpoint")
            with self.assertRaises(ValueError):
                capture(root, out, 3)
            with self.assertRaises(ValueError):
                capture(root, root, 3)
            dst.parent.chmod(0o700)
