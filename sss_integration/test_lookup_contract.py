import tempfile
import unittest
from pathlib import Path

from sss_integration.lookup_contract import read, seal, validate


def fixture():
    return {
        "schema": 1, "source_revision": "a" * 40, "rounds": [3073, 3074],
        "parent_end": 3072,
        "parents": [{"seed": seed, "candidate": c * 64, "checkpoint": "e" * 64,
                     "manifest": "f" * 64, "policy": "1" * 64, "plan": "2" * 64}
                    for seed, c in zip((4201, 4202, 4203), "bcd")],
        "protected_ids_digest": "3" * 64, "practice_exclusion_digest": "4" * 64,
        "panel_digests": {"lookup-diversity-retained-v1": "5" * 64,
                          "3073": "6" * 64, "3074": "7" * 64},
    }


class LookupContractTests(unittest.TestCase):
    def test_seal_read_and_refuse_overwrite_or_tamper(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "receipt.json"
            receipt = fixture()
            pin = seal(path, receipt)
            self.assertEqual(read(path, pin), receipt)
            self.assertFalse(path.stat().st_mode & 0o222)
            with self.assertRaises(FileExistsError):
                seal(path, receipt)
            path.chmod(0o600)
            path.write_text("changed")
            path.chmod(0o400)
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                read(path, pin)

    def test_rejects_unexpected_payload_and_incomplete_panel(self):
        receipt = fixture()
        validate(receipt)
        with self.assertRaisesRegex(ValueError, "Invalid contract"):
            validate({**receipt, "questions": ["not allowed"]})
        bad = {**receipt, "panel_digests": {"3073": "6" * 64}}
        with self.assertRaisesRegex(ValueError, "Invalid panels"):
            validate(bad)
        bad = {**receipt, "parents": [receipt["parents"][0]] * 3}
        with self.assertRaisesRegex(ValueError, "Invalid parents"):
            validate(bad)


if __name__ == "__main__":
    unittest.main()
