"""Exercise the cross-wave join using synthetic success bits only."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.residual.reader_sustain_join import (
    ARMS, N, OFFSETS, ORDER, SIZE, binding, combine, private_file, unpack,
)


def make_record(name):
    def hit(t, metric, i):
        if metric in ("BA", "BA_strict"):
            return bool(i % 2) and (t != 8 or name == "swap")
        return i < 48 or t == 8
    raw = bytes(hit(t, m, i) for t, p, m in ORDER for i in range(N))
    return unpack({}, name, raw, binding({}, name, raw))


class Joining(unittest.TestCase):
    def test_joint_histories(self):
        data = combine({a: make_record(a) for a in ARMS})
        self.assertEqual(tuple(map(len, (data["pairs"], data["joint"], data["histories"],
                                        data["cohistories"]))), (1152, 192, 72, 12))
        for row in data["cohistories"]:
            code = (1 << len(OFFSETS))-1
            self.assertEqual(row["counts"], [[0, 48], [2, 24], [code, 24]] if row["arm"] == "swap"
                             else [[0, 72], [code-2, 24]])
        for row in data["joint"]:
            counts = (row["kept"], row["lost"], row["gained"])
            expected = (48, 48, 0) if row["arm"] == "swap" else (0, 96, 0)
            self.assertEqual(counts, expected if row["offset"] == 8 else (24, 24, 24))

    def test_reject_crossed_memberships(self):
        grids = {a: make_record(a) for a in ARMS}
        key = (0, "fresh", "BA")
        grids["sham"][key] = grids["sham"][key][::-1]
        with self.assertRaisesRegex(ValueError, "Different starts"):
            combine(grids)
        raw = bytes(SIZE)
        seal = binding({"seed": 7612}, "target", raw)
        with self.assertRaisesRegex(ValueError, "Crossed"):
            unpack({"seed": 7613}, "target", raw, seal)
        with self.assertRaisesRegex(ValueError, "Crossed"):
            unpack({"seed": 7612}, "swap", raw, seal)
        for m in ("path", "BB_strict"):
            buf = bytearray(raw)
            buf[ORDER.index((16, "validation", m))*N] = 1
            bad = bytes(buf)
            with self.assertRaisesRegex(ValueError, "Unaligned"):
                unpack({}, "target", bad, binding({}, "target", bad))

    def test_owner_only_and_no_clobber(self):
        with TemporaryDirectory() as folder:
            path = Path(folder).resolve()/"bits"
            for data in (bytes(SIZE-1), bytes(SIZE+1), bytes([2])*SIZE):
                with self.assertRaises(ValueError):
                    private_file(path, data)
            private_file(path, bytes(SIZE))
            self.assertEqual(private_file(path), bytes(SIZE))
            with self.assertRaises(FileExistsError):
                private_file(path, bytes(SIZE))
            (path.parent/"alias").hardlink_to(path)
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                private_file(path)
