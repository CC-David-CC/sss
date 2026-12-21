import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from sss.records import file_sha256
from tools.residual.archive_delta import transfer


def fixture(root, n):
    root.mkdir()
    lines = []
    for key in ["baseline.json", "head.json", "slot0.pt", "slot0.sha256"] + [
        f"r{i:06d}/{k}.json"
        for i in range(1, n + 1)
        for k in ("assessment", "training")
    ]:
        p = root / key
        p.parent.mkdir(exist_ok=True)
        p.write_text(key if key.startswith("r") else str(n))
        p.chmod(0o400)
        lines.append(f"{file_sha256(p)}  {key}\n")
    m = root / "source.sha256"
    m.write_text("".join(lines))
    m.chmod(0o400)
    return file_sha256(m)


class Archive(unittest.TestCase):
    def test_copy(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            a, b, part, out = [root / k for k in ("a", "b", "part", "out")]
            pins = (fixture(a, 512), fixture(b, 576), 576)
            transfer(a, b, part, *pins)
            self.assertFalse((part / "r000512").exists())
            transfer(a, part, out, *pins, restore=True)
            self.assertEqual(file_sha256(out / "source.sha256"), pins[1])
            self.assertFalse((out / "slot0.pt").samefile(part / "slot0.pt"))
            with self.assertRaises(ValueError):
                transfer(a, part, out, *pins, restore=True)
            bad = part / "slot0.pt"
            bad.chmod(0o600)
            bad.write_text("damaged")
            bad.chmod(0o400)
            with self.assertRaises(ValueError):
                transfer(a, part, root / "fail", *pins, restore=True)
            self.assertFalse((root / "fail").exists())
            for folder in (part, out):
                folder.chmod(0o700)
                for p in folder.glob("r*"):
                    p.chmod(0o700)
