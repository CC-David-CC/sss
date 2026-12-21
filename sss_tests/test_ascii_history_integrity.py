import tempfile
import unittest
from pathlib import Path

from sss.records import file_sha256

from tools.residual.dense_history import verify_inputs


class ArchiveManifest(unittest.TestCase):
    def test_uncommitted_or_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            checkpoint = base / "slot0.pt"
            checkpoint.write_bytes(b"fixture")
            checkpoint.chmod(0o400)
            m = base / "source.sha256"
            for lines in [["../slot0.pt"], ["slot0.pt"], ["slot0.pt", "slot0.pt"]]:
                m.write_text(
                    "".join(f"{file_sha256(checkpoint)}  {name}\n" for name in lines)
                )
                m.chmod(0o400)
                with self.subTest(names=lines), self.assertRaises(ValueError):
                    verify_inputs(base, file_sha256(m))
                m.chmod(0o600)

    def test_writable(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            path = base / "source.sha256"
            path.write_text("")
            path.chmod(0o600)
            with self.assertRaisesRegex(ValueError, "read-only"):
                verify_inputs(base, file_sha256(path))
