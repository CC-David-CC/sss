import unittest
from sss.suites.ascii_school.codec_report import checked, CODECS, SKILLS


class Codecs(unittest.TestCase):
    def test_checks(self):
        counts = dict.fromkeys(SKILLS, 1)
        original = dict(
            candidate="x",
            round=257,
            skills={"ascii." + k: v for k, v in counts.items()},
            exact=21,
        )
        packet = dict(
            candidate="x",
            round=257,
            ggml="library",
            seed=4201,
            schedule="constant",
            scores={
                k: dict(bytes=8, exact=21, gained=0, lost=0, skills=counts, loss=1.0)
                for k in CODECS
            },
        )

        def rows():
            return list(checked(packet, original, 4201, "constant", "library"))

        self.assertEqual(len(rows()), 6)
        for k in ("round", "seed", "ggml", "candidate", "schedule"):
            old = packet[k]
            packet[k] = None
            with self.assertRaises(ValueError):
                rows()
            packet[k] = old
        packet["scores"]["mixed_k"]["lost"] = 1
        with self.assertRaises(ValueError):
            rows()
