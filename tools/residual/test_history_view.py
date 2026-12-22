import os
import tempfile
import unittest
from pathlib import Path

from sss.records import file_sha256
from tools.residual.history_view import create_view, verify_view


class HistoryViewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        names = ["baseline.json", "head.json", "slot0.pt", "slot0.sha256"]
        names += [f"r{n:06d}/{name}.json" for n in range(1, 513)
                  for name in ("training", "assessment")]
        for name in names:
            path = self.source / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(name)
            path.chmod(0o400)
        manifest = self.source / "source.sha256"
        manifest.write_text("".join(f"{file_sha256(self.source / n)}  {n}\n" for n in names))
        manifest.chmod(0o400)
        self.pin = file_sha256(manifest)
        for directory in self.source.glob("r??????"):
            directory.chmod(0o500)
        self.source.chmod(0o500)
        self.dest = self.root / "view"

    def tearDown(self):
        self.source.chmod(0o700)
        for directory in self.source.glob("r??????"):
            directory.chmod(0o700)
        self.tmp.cleanup()

    def test_view_uses_only_history_links_and_preserves_parent(self):
        create_view(self.source, self.dest, self.pin, 512)
        verify_view(self.source, self.dest, self.pin, 512)
        self.assertTrue((self.dest / "r000001").is_symlink())
        self.assertFalse((self.dest / "baseline.json").samefile(self.source / "baseline.json"))
        self.assertEqual((self.source / "r000001/assessment.json").stat().st_nlink, 1)
        self.assertFalse(os.path.lexists(self.dest / "slot0.pt"))
        self.assertEqual(file_sha256(self.source / "source.sha256"), self.pin)
        with self.assertRaises(ValueError):
            create_view(self.source, self.dest, self.pin, 512)

    def test_changed_link_and_parent_file_are_rejected(self):
        create_view(self.source, self.dest, self.pin, 512)
        link = self.dest / "r000007"
        link.unlink()
        link.symlink_to(self.source / "r000008", target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "History view differs"):
            verify_view(self.source, self.dest, self.pin, 512)
        link.unlink()
        link.symlink_to(self.source / "r000007", target_is_directory=True)
        record = self.source / "r000007/assessment.json"
        record.chmod(0o600)
        record.write_text("changed")
        record.chmod(0o400)
        with self.assertRaisesRegex(ValueError, "Changed input"):
            verify_view(self.source, self.dest, self.pin, 512)

    def test_changed_baseline_copy_is_rejected(self):
        create_view(self.source, self.dest, self.pin, 512)
        baseline = self.dest / "baseline.json"
        baseline.chmod(0o600)
        baseline.write_text("changed")
        baseline.chmod(0o400)
        with self.assertRaisesRegex(ValueError, "History baseline changed"):
            verify_view(self.source, self.dest, self.pin, 512)

    def test_rejects_view_inside_parent(self):
        with self.assertRaisesRegex(ValueError, "outside parent"):
            create_view(self.source, self.source / "nested", self.pin, 512)


if __name__ == "__main__":
    unittest.main()
