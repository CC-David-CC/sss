from copy import deepcopy
import unittest

from sss.records import file_sha256
from tools.residual.reader_decoding import (
    ROOT, agreement, check, read, references, replication, tables,
)


class FrozenProbes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs = references([ROOT/"address1.jsonl"])
        cls.paths = [ROOT/"decode0.jsonl", ROOT/"decode1.jsonl"]
        cls.probes = read(cls.paths)
        cls.counts = [agreement(tables()), agreement(replication())]

    def test_seals_controls_and_results(self):
        self.assertEqual([file_sha256(path) for path in self.paths], [
            "aa45a8f8d98010d83a8bbbc15143ac46292247b1efff89ba2176f98b2177186e",
            "af28a4f8468179bc833081d6cd58963477d2271a5f1673ceed47a87507eede85"])
        self.assertEqual([x["shift"] for x in self.counts], [8, 16])
        self.assertEqual([x["shuffle"] for x in self.counts], [131, 118])
        for i, (ref, p) in enumerate(zip(self.refs, self.probes, strict=True)):
            self.assertEqual(check(ref, p, self.counts[i >= 4]), dict(replay=True, controls=True, leads=[]))
        self.assertEqual([p["free"]["strict"] for p in self.probes], [0, 0, 1144, 0, 1, 0, 0])
        self.assertEqual([p["probes"]["block8"]["scores"]["practice"]["strict"] for p in self.probes],
                         [0, 0, 1144, 0, 1, 0, 0])

    def test_reject_unmatched_and_inconsistent(self):
        ref, p = self.refs[2], self.probes[2]
        for change in (dict(cell="packet_baseline"), dict(model="0"*64), dict(checkpoint="1"*64),
                       dict(agreements=self.counts[1]), dict(total_s=1801), dict(batch=1)):
            with self.assertRaises(ValueError):
                check(ref, dict(p, **change), self.counts[0])
        for key in ("decoder", "shift", "shuffle"):
            bad = deepcopy(p)
            bad["probes"]["block4"]["compare"][key]["delta"] += 1
            with self.assertRaises(ValueError):
                check(ref, bad, self.counts[0])

    def test_keep_replay_mismatch(self):
        p = deepcopy(self.probes[2])
        p["free"]["common"]["constant"] += 1
        with self.assertRaises(ValueError):
            check(self.refs[2], p, self.counts[0])
        p["cpu_match"]["common"] = False
        self.assertFalse(check(self.refs[2], p, self.counts[0])["replay"])

    def test_second_rotation(self):
        path = ROOT/"rotation2.jsonl"
        probes = ROOT/"decode2.jsonl"
        self.assertEqual(file_sha256(path), "38c2b204bc507a97a95e6b349179bcfade02bbe421c2c166cd27bdb7d460305a")
        self.assertEqual(file_sha256(probes), "47c8b49085ad543630a9106d31ec711d6aabf692f38c9787a7673fa23d6056c5")
        refs = references([ROOT/"address1.jsonl", path])
        self.assertEqual(len(refs), 9)
        for ref, probe in zip(refs[7:], read([probes]), strict=True):
            self.assertEqual(check(ref, probe, self.counts[1]), dict(replay=True, controls=True, leads=[]))
            self.assertEqual(probe["free"]["common"]["distinct"], 1)
            self.assertEqual(probe["free"]["common"]["relevant"]["flips"], 0)
            self.assertEqual(probe["probes"]["block8"]["scores"]["practice"]["strict"], 0)
        runs = read([path])
        self.assertFalse(any(sum(r["retention"]) for r in runs))
        s = runs[-1]["rows"][-1]["scores"]["validation"]["cells"]["familiar"]["stages"]
        self.assertEqual([s[1]["native"][0], s[-1]["helper"][0], s[-1]["strict"]], [121, 1152, 0])

    def test_third_rotation(self):
        paths = [ROOT/k for k in ("address1.jsonl", "rotation2.jsonl", "rotation3.jsonl")]
        path = ROOT/"decode3.jsonl"
        self.assertEqual(file_sha256(paths[-1]), "56fbb1f16a8d815e2ee9c8ccff409e7c330722d1975230f24c409c06d2aac2c6")
        self.assertEqual(file_sha256(path), "dbdce76e22a2825893872f00e799be09c6d770c746d582cd6dd07cfb992dabf6")
        refs = references(paths)
        self.assertEqual(len(refs), 10)
        p, = read([path])
        self.assertEqual(check(refs[-1], p, self.counts[1]), dict(replay=True, controls=True, leads=[]))
        self.assertEqual(p["probes"]["block8"]["scores"]["practice"]["exact"], 111)
        payload = [r for r in read(paths) if r["design"]["cell"] == "sequence_payload"]
        self.assertEqual({r["design"]["seed"] for r in payload}, {7612, 7613, 7614})
        self.assertFalse(any(sum(r["retention"]) for r in payload))

    def test_fourth_rotation(self):
        paths = [ROOT/"address1.jsonl", *(ROOT/f"rotation{i}.jsonl" for i in range(2, 5))]
        path = ROOT/"decode4.jsonl"
        self.assertEqual(file_sha256(paths[-1]), "a9d5eda9a9e0356dd00bb50a77160532f1b463940c8f8ee087aac0543aa437ae")
        self.assertEqual(file_sha256(path), "289f180eeb1cfc16e7c5bfad2ecd63f9e7ee8e8df94e718fbdd71340aece4625")
        refs = references(paths)
        self.assertEqual(len(refs), 11)
        p, = read([path])
        self.assertEqual(check(refs[-1], p, self.counts[1]), dict(replay=True, controls=True, leads=[]))
        self.assertEqual(p["probes"]["block8"]["scores"]["practice"]["exact"], 103)
        self.assertEqual(sum(sum(r["retention"]) for r in read(paths)), 0)

    def test_fifth_rotation(self):
        paths = [ROOT/"address1.jsonl", *(ROOT/f"rotation{i}.jsonl" for i in range(2, 6))]
        path = ROOT/"decode5.jsonl"
        self.assertEqual(file_sha256(paths[-1]), "207a8717cf933a2fd49c3070af755d791017990ebd28648ed8feaee51d4e673e")
        self.assertEqual(file_sha256(path), "40d9e4e9a91fc1cf052a743483b2fcb4c3308f4ebdd57ca294852c104c0b2c44")
        refs = references(paths)
        self.assertEqual(len(refs), 13)
        for ref, p, n in zip(refs[-2:], read([path]), (91, 89), strict=True):
            self.assertEqual(check(ref, p, self.counts[1]), dict(replay=True, controls=True, leads=[]))
            self.assertEqual(p["probes"]["block8"]["scores"]["practice"]["exact"], n)
        self.assertEqual(sum(sum(r["retention"]) for r in read(paths)), 0)

    def test_sixth_rotation(self):
        paths = [ROOT/"address1.jsonl", *(ROOT/f"rotation{i}.jsonl" for i in range(2, 7))]
        path = ROOT/"decode6.jsonl"
        self.assertEqual(file_sha256(paths[-1]), "6009c3705d7f7816dae5c89d21f9e68ac5aae54419db9ab5ea97a75803cdcfe9")
        self.assertEqual(file_sha256(path), "603d9d43a94102d4025db90bd0564229d4da4ca629234236cb1b1e7061abd9ab")
        refs = references(paths)
        self.assertEqual(len(refs), 16)
        for ref, p, n in zip(refs[-3:], read([path]), (107, 80, 92), strict=True):
            self.assertEqual(check(ref, p, self.counts[1]), dict(replay=True, controls=True, leads=[]))
            self.assertEqual(p["probes"]["block8"]["scores"]["practice"]["exact"], n)
        payload = [r for r in read(paths) if r["design"]["cell"].startswith("sequence_payload")]
        self.assertEqual(len(payload), 6)
        self.assertFalse(any(sum(r["retention"]) for r in payload))

    def test_rotation_7(self):
        paths = [ROOT/"address1.jsonl", *(ROOT/f"rotation{i}.jsonl" for i in range(2, 8))]
        path = ROOT/"decode7.jsonl"
        self.assertEqual(file_sha256(paths[-1]), "75d68d42bb011e6894553570f18da8616c4a30cd5cc0d408857b903cb5222618")
        self.assertEqual(file_sha256(path), "d6b5a4f2e8c45f9a462bf69b90dac3ec103f3f857b37ed4a924919856ac1c6b1")
        refs = references(paths)
        self.assertEqual(len(refs), 18)
        for ref, p, n in zip(refs[-2:], read([path]), [94, 97], strict=True):
            self.assertEqual(check(ref, p, self.counts[1]), dict(replay=True, controls=True, leads=[]))
            self.assertEqual(p["probes"]["block8"]["scores"]["practice"]["exact"], n)
        self.assertFalse(any(sum(r["retention"]) for r in read(paths)))

    def test_rotation_8(self):
        paths = [ROOT/"address1.jsonl", *(ROOT/f"rotation{i}.jsonl" for i in range(2, 9))]
        path = ROOT/"decode8.jsonl"
        self.assertEqual(file_sha256(paths[-1]), "b53d78eef23b51441400e4d4b8c0ade112f2c1700e27941c4a0dce9904b055c3")
        self.assertEqual(file_sha256(path), "3cb879e2682464fc005e7471c9de8a47e8a9b19f9a41f5b918df4b2929b83fd7")
        refs = references(paths)
        self.assertEqual(len(refs), 19)
        for ref, p, n in zip(refs[-1:], read([path]), [89], strict=True):
            self.assertEqual(check(ref, p, self.counts[1]), dict(replay=True, controls=True, leads=[]))
            self.assertEqual(p["probes"]["block8"]["scores"]["practice"]["exact"], n)
        baselines = [r for r in read(paths) if r["design"]["cell"].endswith("_baseline")]
        self.assertEqual(len(baselines), 6)
        self.assertFalse(any(sum(r["retention"]) for r in baselines))

    def test_rotation_9(self):
        paths = [ROOT/"address1.jsonl", *(ROOT/f"rotation{i}.jsonl" for i in range(2, 10))]
        path = ROOT/"decode9.jsonl"
        self.assertEqual(file_sha256(paths[-1]), "32d9b3e9951c101dae315e5bdfae64bdf0ec37d693d95b33cbd25345d38b27bb")
        self.assertEqual(file_sha256(path), "a8111181dd045a3d0ef238922af1ec3afcec5048934788c2516e44fc09af5a53")
        refs = references(paths)
        self.assertEqual(len(refs), 20)
        for ref, p, n in zip(refs[-1:], read([path]), [1150], strict=True):
            self.assertEqual(check(ref, p, self.counts[1]), dict(replay=True, controls=True, leads=[]))
            self.assertEqual(p["probes"]["block8"]["scores"]["practice"]["exact"], n)

    def test_rotation_10(self):
        paths = [ROOT/"address1.jsonl", *(ROOT/f"rotation{i}.jsonl" for i in range(2, 11))]
        path = ROOT/"decode10.jsonl"
        self.assertEqual(file_sha256(paths[-1]), "7b85f07ea4e73530a1010e5e63b94fa67d68656cfc62f31783d7415786fc8c56")
        self.assertEqual(file_sha256(path), "8fd277382d98217510643972f65ca61872ed22600289118bb72edebaeadc41e3")
        refs = references(paths)
        self.assertEqual(len(refs), 22)
        for ref, p, n in zip(refs[-2:], read([path]), [1151, 100], strict=True):
            self.assertEqual(check(ref, p, self.counts[1]), dict(replay=True, controls=True, leads=[]))
            self.assertEqual(p["probes"]["block8"]["scores"]["practice"]["exact"], n)
