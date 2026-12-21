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

    def test_opening(self):
        from tools.residual.schema_key import opening

        for tool, key in [(LOOK, b"label"), (WEATHER, b"city")]:
            prefix = (
                bytes([BOS, TOOLS]) + compact([tool]).encode() + bytes([EOM, ASSISTANT])
            )
            fixed = OPEN + key + b'":"'
            self.assertEqual(opening(prefix, 65), 65)
            for i in range(1, len(fixed)):
                self.assertEqual(opening(prefix + fixed[:i], 65), fixed[i])
            for suffix in (fixed, fixed + b"foo", OPEN + b"x"):
                self.assertEqual(opening(prefix + suffix, 65), 65)
        self.assertEqual(opening(OPEN, 65), 65)

    def test_envelope(self):
        from sss.suites.ascii_school.chat import END_CALL
        from tools.residual.schema_key import envelope

        for tool, key, suffix in [
            (LOOK, b"label", b'},"name":"read_box"}'),
            (WEATHER, b"city", b'},"name":"forecast","namespace":"mcp__weather"}'),
        ]:
            prefix = (
                bytes([BOS, TOOLS])
                + compact([tool]).encode()
                + bytes([EOM, ASSISTANT])
                + OPEN
                + key
                + b'":'
            )
            value = compact('A "name"').encode()
            for i in range(1, len(value)):
                self.assertEqual(envelope(prefix + value[:i], 65), 65)
            tail = suffix + bytes([END_CALL])
            for i, c in enumerate(tail):
                self.assertEqual(envelope(prefix + value + tail[:i], 65), c)
            self.assertEqual(envelope(prefix + value + tail, 65), 65)
            self.assertEqual(envelope(prefix + value + tail + bytes([CALL]), 65), 123)
