import unittest

from sss.suites.ascii_school.chat import (
    ASSISTANT,
    BOS,
    CALL,
    EOM,
    LOOK,
    TOOLS,
    WEATHER,
    compact,
)
from tools.residual.schema_key import OPEN, choose, exact


class SchemaTest(unittest.TestCase):
    def test_boundary(self):
        prefix = (
            bytes([BOS, TOOLS]) + compact([LOOK]).encode() + bytes([EOM, ASSISTANT])
        )
        for i, letter in enumerate(b"label"):
            self.assertEqual(choose(prefix + OPEN + b"label"[:i], 34), letter)
        for suffix in (
            b"",
            bytes([CALL]),
            OPEN + b"label",
            OPEN + b'label":"',
            OPEN + b"x",
        ):
            self.assertEqual(choose(prefix + suffix, 7), 7)
        self.assertEqual(choose(OPEN + b"labe", 34), 34)
        ambiguous = (
            bytes([BOS, TOOLS]) + compact([LOOK, WEATHER]).encode() + bytes([EOM])
        )
        self.assertEqual(choose(ambiguous + OPEN, 7), 7)

    def test_first_error(self):
        prefix = (
            bytes([BOS, TOOLS]) + compact([LOOK]).encode() + bytes([EOM, ASSISTANT])
        )
        answer = OPEN + b'label":"abc"}'
        ids = prefix + answer
        pair = ids, bytes(len(prefix)) + bytes([1]) * len(answer)
        pred = list(ids[1:])
        self.assertEqual(exact(pair, pred), "unchanged")
        pred[ids.index(b'label":"abc') + 3] = 34
        self.assertEqual(exact(pair, pred), "rescued")
        pred[-3] = 0
        self.assertEqual(exact(pair, pred), "failed")
        self.assertEqual(exact(pair, pred[: len(prefix) - 1] + [0]), "failed")
