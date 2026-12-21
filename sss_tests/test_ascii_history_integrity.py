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

    def test_next_look_requires_full_512_prefix(self):
        import json

        from tools.residual.dense_history import compare_prefix

        prior = Path(__file__).resolve().parents[1] / "docs/residual/dense512"
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for name in ("skills.csv", "rounds.csv"):
                (dest / name).write_bytes((prior / name).read_bytes())
            history = json.loads((prior / "decisions.json").read_bytes())
            decisions = dest / "decisions.json"
            decisions.write_text(json.dumps(history + [{"round": 1024}]))
            compare_prefix(prior, dest, 1024)
            history[-1]["round"] = 511
            decisions.write_text(json.dumps(history + [{"round": 1024}]))
            with self.assertRaisesRegex(ValueError, "decision"):
                compare_prefix(prior, dest, 1024)
            with self.assertRaisesRegex(ValueError, "horizon"):
                compare_prefix(prior, dest, 768)

    def test_interim_cannot_add_a_look(self):
        import json

        from tools.residual.dense_history import compare_prefix

        prior = Path(__file__).resolve().parents[1] / "docs/residual/dense512"
        compare_prefix(prior, prior, 576, interim=True)
        with self.assertRaisesRegex(ValueError, "horizon"):
            compare_prefix(prior, prior, 1024, interim=True)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for name in ("skills.csv", "rounds.csv"):
                (dest / name).write_bytes((prior / name).read_bytes())
            history = json.loads((prior / "decisions.json").read_bytes())
            (dest / "decisions.json").write_text(json.dumps(history + [{"round": 576}]))
            with self.assertRaisesRegex(ValueError, "decision"):
                compare_prefix(prior, dest, 576, interim=True)

    def test_doubling_prefix(self):
        from tools.residual.dense_history import check_horizon, previous_look

        for n, cut in [
            (512, 256),
            (576, 512),
            (960, 512),
            (1024, 512),
            (1088, 1024),
            (1984, 1024),
            (2048, 1024),
            (2112, 2048),
            (4032, 2048),
            (4096, 2048),
        ]:
            interim = n != 2 * cut
            check_horizon(n, interim)
            self.assertEqual(previous_look(n), cut)
            with self.assertRaises(ValueError):
                check_horizon(n, not interim)
        for n in [1025, 2049, 4160, 1024.0]:
            with self.assertRaises(ValueError):
                check_horizon(n, True)
