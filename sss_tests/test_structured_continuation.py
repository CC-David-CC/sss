from copy import deepcopy
import unittest

from tools.residual.audit_structured_delayed import milestones
from tools.residual.structured_continuation import PIN, STEPS, order, paired, parents, validate


class Resume(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior = parents()[0]
        cls.shuffle = order()

    def test_order(self):
        self.assertEqual(self.shuffle, "edab6d0e3f79eeb916342e93768f1f5a14aa8635ebed384dd8299d40cd5e5948")
        self.assertEqual(STEPS[-2:], (141312, 147456))

    def test_streamed_order_matches_flat_shuffle_across_blocks(self):
        from random import Random
        from sss.records import digest

        rng = Random(7310)
        ids = [v for _ in range(1025) for v in rng.sample(range(768), 768)]
        for epochs in (0, 1, 511, 512, 513, 1025, 1024, 512):
            self.assertEqual(order(96*epochs), digest(ids[:768*epochs]))

    def test_group_intersection(self):
        a = dict(groups=[1, 0, 1, 0]*12)
        b = dict(groups=[1, 1, 0, 0]*12)
        self.assertEqual(paired(a, b), [1, 0, 0, 0]*12)
        for invalid in ([0]*47, [2]*48, [0.]*48):
            with self.assertRaises(ValueError):
                paired(a, dict(groups=invalid))

    def test_parent_and_timer_boundary(self):
        prior = self.prior
        last = prior["rows"][-1]
        rows = [dict(deepcopy(last), step=step, model=f"{step:064x}", elapsed=4.+i*2,
                     train_s=1.+i, exact_change=dict(retained=last["exact"], gained=0, lost=0))
                for i, step in enumerate(STEPS)]
        run = dict(branch="continue", seed=7310, torch=prior["torch"], parent=PIN, order=self.shuffle,
                   model=last["model"], checkpoint=prior["receipt"]["sha256"], schedule=list(STEPS),
                   train_tokens=39321600, split=dict(split=1, step=2, model="ab"*32),
                   restore_s=1., check_s=1., split_s=1., rows=rows, milestones=milestones(prior["rows"]+rows),
                   receipt=dict(prior["receipt"], model=rows[-1]["model"], cursor=147456, sha256="cd"*32))
        validate(run, prior, self.shuffle)
        for key, value in (("branch", "full_ft"), ("model", "ff"*32), ("restore_s", 4.),
                           ("checkpoint", "ff"*32), ("order", prior["order"])):
            with self.assertRaises(ValueError):
                validate(dict(run, **{key: value}), prior, self.shuffle)
        rows[0]["exact_change"]["lost"] += 1
        with self.assertRaises(ValueError):
            validate(run, prior, self.shuffle)

    def test_only_locked_extensions(self):
        from tools.residual.structured_continuation import next_steps

        for start in (98304, 147456, 196608, 245760, 294912, 344064, 393216, 442368, 491520,
                      540672, 589824, 638976, 688128, 737280, 786432,
                      835584, 884736, 933888, 983040):
            self.assertEqual(next_steps(start), tuple(start+6144*i for i in range(1, 9)))
        for start in (92160, 100000, 239616, 251904, 399360, 534528, 546816, 694272, 780288,
                      829440, 878592, 940032, 989184, 1032192):
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                next_steps(start)

    def test_chain_and_milestones_survive_another_restart(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from sss.records import file_sha256
        from tools.residual.structured_continuation import chain, next_steps, parents

        def segment(old, pin):
            last = old["rows"][-1]
            steps = next_steps(last["step"])
            rows = [dict(deepcopy(last), step=step, model=f"{step:064x}", elapsed=5.+2*i,
                         train_s=1.+i, exact_change=dict(retained=last["exact"], gained=0, lost=0))
                    for i, step in enumerate(steps)]
            return dict(branch=old["branch"], seed=7310, torch=old["torch"], parent=pin, order=self.shuffle,
                        model=last["model"], checkpoint=old["receipt"]["sha256"], schedule=list(steps),
                        train_tokens=39321600, split=dict(split=1, step=2, model="ab"*32),
                        restore_s=1., check_s=1., split_s=1., rows=rows,
                        milestones=milestones(old["rows"]+rows),
                        receipt=dict(old["receipt"], model=rows[-1]["model"], cursor=steps[-1],
                                     sha256=f"{steps[-1]+1:064x}"))

        paired = dict(both=0, continue_only=0, full_ft_only=0, neither=48, continue_minus_full_ft=0)
        with TemporaryDirectory() as folder, patch("tools.residual.structured_continuation.order",
                                                   return_value=self.shuffle):
            anchor = parents()
            paths, pin = [], PIN
            for length in (36, 44, 52):
                item = Path(folder)/f"{length}.json"
                item.write_text(json.dumps(dict(runs=[segment(r, pin) for r in anchor], paired=paired)))
                paths.append(item)
                anchor, pin = chain(paths)
                self.assertEqual(pin, file_sha256(item))
                self.assertEqual(len(anchor[0]["rows"]), length)
                self.assertEqual(anchor[0]["milestones"]["first_fit"], 12288)
            with self.assertRaisesRegex(ValueError, "lineage"):
                chain(paths[1:])

    def test_archived_pair_147456(self):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/"pair147456.json"])
        self.assertEqual(pin, "8c6033a2ce0b94dd77a14f0f49d6a7e8697c3a8ff38c2a0279abcd6312e296b4")
        for run, expected, location in zip(runs, ([4, 4, 6, 3, 3, 3, 5, 1], [2, 2, 4, 3, 1, 4, 2, 3]),
                                           (48, 0), strict=True):
            self.assertEqual(len(run["rows"]), 36)
            self.assertFalse(any(row["groups"] for row in run["rows"]))
            last = run["rows"][-8:]
            self.assertEqual([row["exact"] for row in last], expected)
            self.assertEqual([row["trace_groups"] for row in last], [location]*8)
            self.assertEqual(last[-1]["fit"], 768)
            for edit in ("key", "relation", "needed", "order"):
                self.assertEqual(last[-1]["edits"][edit]["both"], 0)

    def test_archived_pair_196608(self):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/"pair147456.json", root/"pair196608.json"])
        self.assertEqual(pin, "8a69964ab55b497accd3c8a0d7f8ddc810589faae9b6701412f27163e176d004")
        for run, expected, count in zip(runs, ([7, 3, 5, 5, 3, 4, 5, 3], [3, 5, 2, 4, 2, 4, 4, 4]),
                                        (32, 34), strict=True):
            rows = run["rows"]
            self.assertEqual(len(rows), 44)
            self.assertFalse(any(row["groups"] for row in rows))
            self.assertEqual(sum(r["fit"] >= 730 for r in rows), count)
            self.assertEqual([r["exact"] for r in rows[-8:]], expected)
            self.assertEqual(rows[-1]["fit"], 768)
            self.assertEqual(rows[-1]["edits"]["order"]["both"], 0)
            self.assertIsNone(run["milestones"]["first_transfer"])

    def test_archived_pair_245760(self):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/f"pair{step}.json" for step in (147456, 196608, 245760)])
        self.assertEqual(pin, "d6fd1f6696ae90d45a269b75081af25a28cfd9d9727f69f93e6f91f681332311")
        for run, exact, retained, fit, locations in zip(
            runs, ([3, 8, 3, 1, 5, 4, 4, 2], [5, 1, 5, 0, 2, 4, 4, 4]),
            ([1, 1, 1, 1, 1, 4, 2, 1], [3, 0, 1, 0, 0, 0, 2, 2]), (40, 42), (48, 0), strict=True
        ):
            rows = run["rows"]
            self.assertEqual(len(rows), 52)
            self.assertFalse(any(row["groups"] for row in rows))
            self.assertEqual(sum(row["fit"] >= 730 for row in rows), fit)
            self.assertEqual([row["exact"] for row in rows[-8:]], exact)
            self.assertEqual([row["exact_change"]["retained"] for row in rows[-8:]], retained)
            self.assertEqual([row["trace_groups"] for row in rows[-8:]], [locations]*8)
            self.assertEqual(rows[-1]["fit"], 768)
            self.assertEqual(rows[-1]["edits"]["order"]["both"], 0)
            self.assertIsNone(run["milestones"]["first_transfer"])

    def test_archived_pair_294912(self):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/f"pair{s}.json" for s in (147456, 196608, 245760, 294912)])
        self.assertEqual(pin, "67695eae7b003f215f9671de9dc5402d19e165e838465ba92b2db87d8a47e677")
        for run, exact, retained, fit, locations in zip(
            runs, ([3, 1, 4, 2, 4, 3, 6, 3], [2, 5, 7, 1, 2, 5, 3, 5]),
            ([1, 0, 0, 1, 1, 1, 1, 2], [1, 2, 4, 1, 1, 2, 2, 1]), (48, 50), (48, 0), strict=True
        ):
            rows = run["rows"]
            self.assertEqual(len(rows), 60)
            self.assertFalse(any(row["groups"] for row in rows))
            self.assertEqual(sum(row["fit"] >= 730 for row in rows), fit)
            self.assertEqual([row["exact"] for row in rows[-8:]], exact)
            self.assertEqual([row["exact_change"]["retained"] for row in rows[-8:]], retained)
            self.assertEqual([row["trace_groups"] for row in rows[-8:]], [locations]*8)
            self.assertEqual(rows[-1]["fit"], 768)
            for key in ("key", "relation", "needed", "order"):
                self.assertEqual(rows[-1]["edits"][key]["both"], 0)
            self.assertIsNone(run["milestones"]["first_transfer"])

    def test_archived_pair_344064(self):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/f"pair{s}.json" for s in range(147456, 344065, 49152)])
        self.assertEqual(pin, "401ac67bd376a750a0f1a748c490840b9c24cfd7e28ac652c61280f8dc6a4fec")
        for run, exact, retained, fit, locations in zip(
            runs, ([3, 4, 3, 6, 5, 5, 4, 4], [3, 3, 3, 6, 4, 4, 3, 4]),
            ([2, 2, 1, 2, 3, 2, 3, 3], [2, 2, 1, 2, 2, 1, 1, 1]), (56, 58), (48, 0), strict=True
        ):
            rows = run["rows"]
            self.assertEqual(len(rows), 68)
            self.assertFalse(any(row["groups"] for row in rows))
            self.assertEqual(sum(row["fit"] >= 730 for row in rows), fit)
            self.assertEqual([row["exact"] for row in rows[-8:]], exact)
            self.assertEqual([row["exact_change"]["retained"] for row in rows[-8:]], retained)
            self.assertEqual([row["trace_groups"] for row in rows[-8:]], [locations]*8)
            self.assertEqual(rows[-1]["fit"], 768)
            for key in ("key", "relation", "needed"):
                self.assertEqual(rows[-1]["edits"][key]["both"], 0)
            self.assertIsNone(run["milestones"]["first_transfer"])

    def test_archived_pair_393216(self):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/f"pair{s}.json" for s in range(147456, 393217, 49152)])
        self.assertEqual(pin, "e3f9a763ab5568a6c303b4f4f3c285c74d995b2b6a32cdc27f81d1529b5e85cf")
        for run, exact, retained, fit, locations, final in zip(
            runs, ([6, 9, 5, 6, 3, 7, 2, 5], [5, 3, 4, 2, 3, 1, 1, 3]),
            ([4, 5, 3, 3, 3, 3, 2, 2], [4, 3, 2, 1, 2, 1, 1, 1]), (64, 66),
            ([48]*6+[47, 48], [0]*8), (768, 767), strict=True
        ):
            rows = run["rows"]
            self.assertEqual(len(rows), 76)
            self.assertFalse(any(row["groups"] for row in rows))
            self.assertEqual(sum(row["fit"] >= 730 for row in rows), fit)
            self.assertEqual([row["exact"] for row in rows[-8:]], exact)
            self.assertEqual([row["exact_change"]["retained"] for row in rows[-8:]], retained)
            self.assertEqual([row["trace_groups"] for row in rows[-8:]], locations)
            self.assertEqual(rows[-1]["fit"], final)
            for key in ("key", "relation", "needed", "order"):
                self.assertEqual(rows[-1]["edits"][key]["both"], 0)
            self.assertIsNone(run["milestones"]["first_transfer"])

    def test_archived_pair_442368(self):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/f"pair{s}.json" for s in range(147456, 442369, 49152)])
        self.assertEqual(pin, "4b3cf5124bb4fb9a84d0d21c93fb09c00fd04a2c8067cc36d679429e760f22a6")
        for run, exact, retained, fit, locations, key in zip(
            runs, ([5, 4, 5, 4, 6, 4, 4, 5], [4, 4, 1, 3, 2, 1, 1, 3]),
            ([5, 4, 2, 3, 2, 4, 3, 4], [3, 2, 1, 1, 0, 0, 1, 0]), (72, 74), (48, 0), (0, 1), strict=True
        ):
            rows = run["rows"]
            self.assertEqual(len(rows), 84)
            self.assertFalse(any(row["groups"] for row in rows))
            self.assertEqual(sum(row["fit"] >= 730 for row in rows), fit)
            self.assertEqual([row["exact"] for row in rows[-8:]], exact)
            self.assertEqual([row["exact_change"]["retained"] for row in rows[-8:]], retained)
            self.assertEqual([row["trace_groups"] for row in rows[-8:]], [locations]*8)
            self.assertEqual(rows[-1]["fit"], 768)
            self.assertEqual(rows[-1]["edits"]["key"]["both"], key)
            for name in ("relation", "needed", "order"):
                self.assertEqual(rows[-1]["edits"][name]["both"], 0)
            self.assertIsNone(run["milestones"]["first_transfer"])

    def test_archived_pair_491520(self):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/f"pair{s}.json" for s in range(147456, 491521, 49152)])
        self.assertEqual(pin, "b1b0b7ffc0b8a22a3acd190175159c8bebb7c9f83c6b4e29031aea3d9b8ed250")
        report = (root/"FIT5120.md").read_text().splitlines()
        for a, b in zip(*(r["rows"][-8:] for r in runs), strict=True):
            fields = [str(v) for r in (a, b) for v in (r["fit"], r["exact"], r["exact_change"]["retained"])]
            self.assertIn(f"|{a['step']:,}|"+"|".join(fields)+"|", report)
        for run, fit, locations, order_flips in zip(runs, (80, 82), (48, 0), (45, 44), strict=True):
            rows = run["rows"]
            self.assertEqual(len(rows), 92)
            self.assertFalse(any(row["groups"] for row in rows))
            self.assertEqual(sum(row["fit"] >= 730 for row in rows), fit)
            self.assertEqual([row["trace_groups"] for row in rows[-8:]], [locations]*8)
            self.assertEqual(rows[-1]["fit"], 768)
            self.assertEqual(rows[-1]["edits"]["order"]["flips"], order_flips)
            self.assertIsNone(run["milestones"]["first_transfer"])

    def test_archived_pair_540672(self):
        self.check_postfit_report(
            540672, "642ed6f45d89734c1ae91447190462c5faece4e9c071519a3e9b75071273f1a1",
            100, (88, 90), (7, 0), (3, 4),
        )

    def test_archived_pair_589824(self):
        self.check_postfit_report(
            589824, "7e5a0d314782aa3805ae1c4b01a17871e3d7eee712fd3f7b0f3d76136ea53a1e",
            108, (96, 98), (2, 0), (4, 4),
        )

    def test_eight_transitions_include_parent(self):
        import json
        from pathlib import Path
        from tools.residual.structured_continuation import transitions

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        prior, runs = [json.loads((root/f"pair{step}.json").read_bytes())["runs"] for step in (540672, 589824)]
        for old, run, retained, lost in zip(prior, runs, (15, 16), (16, 11), strict=True):
            parent, rows = old["rows"][-1], run["rows"]
            totals = transitions(parent, rows)
            self.assertEqual(totals["exact"], dict(retained=retained, gained=lost, lost=lost))
            self.assertEqual(totals["groups"], dict(retained=0, gained=0, lost=0))
            self.assertTrue(all(0 <= n <= 384 for n in totals["forced_exact"].values()))
            self.assertGreater(totals["flips"]["order"], totals["flips"]["key"])
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                transitions(parent, rows[1:])
            with self.assertRaisesRegex(ValueError, "Broken"):
                transitions(dict(parent, exact=0), rows)

    def check_postfit_report(self, end, digest, readings, high_fit, rescues, losses):
        from pathlib import Path
        from tools.residual.structured_continuation import chain

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        runs, pin = chain([root/f"pair{s}.json" for s in range(147456, end+1, 49152)])
        self.assertEqual(pin, digest)
        report = (root/f"FIT{end//96}.md").read_text().splitlines()
        for a, b in zip(*(r["rows"][-8:] for r in runs), strict=True):
            fields = [str(v) for r in (a, b) for v in (r["fit"], r["exact"], r["exact_change"]["retained"])]
            self.assertIn(f"|{a['step']:,}|"+"|".join(fields)+"|", report)
        for name, label in (("key", "Key"), ("relation", "Relation"), ("needed", "Needed fact"),
                            ("order", "Order"), ("ids", "IDs"), ("irrelevant", "Irrelevant fact"),
                            ("alternative", "Alternative")):
            edits = [r["rows"][-1]["edits"][name] for r in runs]
            self.assertIn("|"+label+"|"+"|".join(f"{e['both']}/{e['flips']}" for e in edits)+"|", report)
        for run, fit, locations, rescue, lost in zip(runs, high_fit, (48, 0), rescues, losses, strict=True):
            rows = run["rows"]
            self.assertEqual(len(rows), readings)
            self.assertFalse(any(row["groups"] for row in rows))
            self.assertEqual(sum(row["fit"] >= 730 for row in rows), fit)
            self.assertEqual([row["trace_groups"] for row in rows[-8:]], [locations]*8)
            patch = rows[-1]["patches"]["support"]
            self.assertEqual((patch["rescued"], patch["lost"]), (rescue, lost))
            self.assertIsNone(run["milestones"]["first_transfer"])

    def test_archived_pair_638976(self):
        self.check_postfit_report(
            638976, "c45a9c702b9ea6c8abb9ac4f43aacd286f2104829450fec82c21e48aeafb18ec",
            116, (104, 106), (5, 0), (3, 3),
        )
        self.check_transition_report(638976)

    def check_transition_report(self, end):
        import json
        from pathlib import Path
        from tools.residual.structured_continuation import transitions

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/post-fit"
        prior, runs = [json.loads((root/f"pair{step}.json").read_bytes())["runs"] for step in (end-49152, end)]
        report = (root/f"FIT{end//96}.md").read_text().splitlines()
        for name, parent, run in zip(("Teaching", "Full tuning"), prior, runs, strict=True):
            totals = transitions(parent["rows"][-1], run["rows"])
            self.assertEqual(list(totals["groups"].values()), [0, 0, 0])
            counts = [totals["exact"][k] for k in ("retained", "lost", "gained")]
            counts += [totals["forced_exact"][k] for k in ("support", "wrong")]
            counts += [totals["flips"][k] for k in ("key", "order")]
            self.assertIn("|"+name+"|"+"|".join(map(str, counts))+"|", report)
        for label, source, key in (("Restore", None, "restore_s"), ("Boundary", None, "check_s"),
                                   ("Split and rollback", None, "split_s"), ("Updates", "last", "train_s"),
                                   ("Elapsed through probe", "last", "elapsed"), ("Prepare", "receipt", "prepare_s"),
                                   ("Stream write", "receipt", "write_s"), ("Archive and verify", "receipt", "archive_s")):
            records = [r["rows"][-1] if source == "last" else r[source] if source else r for r in runs]
            self.assertIn("|"+label+"|"+"|".join(f"{r[key]:.3f}" for r in records)+"|", report)

    def test_archived_pair_688128(self):
        self.check_postfit_report(
            688128, "e88f838427e16e37c9245be68ce426df5a05db20372617b0bccfc0e2cf2a83f0",
            124, (112, 114), (2, 1), (0, 2),
        )
        self.check_transition_report(688128)

    def test_curve_688128(self):
        from xml.etree import ElementTree

        from tools.residual.structured_postfit_curve import PRIOR, render, summarize

        with self.assertRaisesRegex(ValueError, "entire block"):
            summarize(688127)
        pin, summaries = summarize(688128)
        self.assertEqual(pin, "e88f838427e16e37c9245be68ce426df5a05db20372617b0bccfc0e2cf2a83f0")
        svg = render(summaries)
        self.assertEqual(svg, PRIOR.with_name("curve688128.svg").read_text())
        ticks = [e for e in ElementTree.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")
                 if e.get("text-anchor") == "middle" and e.get("font-size") == "14"]
        self.assertEqual((ticks[0].text, ticks[-1].text), ("147,456", "688,128"))
        xs = [float(e.get("x")) for e in ticks]
        self.assertGreaterEqual(min(b-a for a, b in zip(xs, xs[1:])), 88)
        lines = PRIOR.with_name("FIT7168.md").read_text().splitlines()
        for label, source in (("Setup and resume", "startup"), ("Training", "updates"),
                              ("Other elapsed", "other"), ("Preparation", "prepare"),
                              ("Archive", "archive")):
            self.assertIn("|"+label+"|"+"|".join(f"{cost[source]:.3f}" for cost, _ in summaries)+"|", lines)
        for (cost, points), expected in zip(summaries, ((5, 12, 5), (1, 23, 11)), strict=True):
            self.assertEqual(cost["positions"], 550502400)
            self.assertEqual([p["step"] for p in points], list(range(147456, 688129, 49152)))
            self.assertEqual(sum(p["groups"]["retained"] for p in points), 0)
            last = points[-1]
            self.assertEqual((6144-last["fit"], last["originals"], last["exact"]["retained"]), expected)

    def test_archived_pair_737280(self):
        from tools.residual.structured_postfit_curve import PRIOR, summarize

        digest = "d0b50be660cd3206a7c9a7debe463a268109a793e6d80ca6db81cf10e973dcca"
        self.check_postfit_report(737280, digest, 132, (120, 122), (5, 1), (0, 2))
        self.check_transition_report(737280)
        pin, summaries = summarize(737280)
        self.assertEqual(pin, digest)
        lines = PRIOR.with_name("FIT7680.md").read_text().splitlines()
        for label, source in (("Setup and resume", "startup"), ("Training", "updates"),
                              ("Other elapsed", "other"), ("Preparation", "prepare"),
                              ("Archive", "archive")):
            self.assertIn("|"+label+"|"+"|".join(f"{cost[source]:.3f}" for cost, _ in summaries)+"|", lines)
        for label, wins, (cost, points) in zip(("Teaching", "Full tuning"), (4, 6), summaries, strict=True):
            self.assertEqual(cost["positions"], 589824000)
            self.assertEqual(len(points), 13)
            patches = [t["forced_exact"] for t in points]
            self.assertEqual(sum(z["support"] > z["wrong"] for z in patches), wins)
            counts = [sum(t["originals"] for t in points)]
            counts.extend(sum(z[k] for z in patches) for k in ("support", "wrong"))
            counts.extend(sum(t["flips"][k] for t in points) for k in ("key", "order"))
            self.assertIn("|"+label+"|"+"|".join(map(str, counts))+"|", lines)

    def test_archived_pair_786432(self):
        import json
        from tools.residual.structured_postfit_curve import PRIOR, summarize

        digest = "f7f09f10b7a2415cdaf46bff48cc46b18b7702415ff5b0a358a9b3b5a5ca908f"
        self.check_postfit_report(786432, digest, 140, (128, 130), (6, 4), (2, 3))
        self.check_transition_report(786432)
        pin, summaries = summarize(786432)
        self.assertEqual(pin, digest)
        lines = PRIOR.with_name("FIT8192.md").read_text().splitlines()
        for label, source in (("Setup and resume", "startup"), ("Training", "updates"),
                              ("Other elapsed", "other"), ("Preparation", "prepare"),
                              ("Archive", "archive")):
            self.assertIn("|"+label+"|"+"|".join(f"{cost[source]:.3f}" for cost, _ in summaries)+"|", lines)
        blocks = [json.loads(PRIOR.with_name(f"pair{s}.json").read_bytes())["runs"]
                  for s in range(147456, 786433, 49152)]
        edits = ("key", "relation", "needed", "order", "ids", "irrelevant", "alternative")
        for label, arm, (cost, points), forced in zip(("Teaching", "Full tuning"), zip(*blocks, strict=True),
                                                       summaries, ((420, 471), (285, 311)), strict=True):
            self.assertEqual(cost["positions"], 629145600)
            self.assertEqual(len(points), 14)
            self.assertEqual(points[-1]["fit"], 6143)
            self.assertEqual(tuple(sum(t["forced_exact"][k] for t in points) for k in ("support", "wrong")), forced)
            self.assertEqual([arm[-1]["rows"][-1][k] for k in ("stop", "top_row", "unique")], [48, 2, 12])
            for window, group in (("Latest", arm[-1:]), ("Cumulative", arm)):
                rows = [row for run in group for row in run["rows"]]
                counts = [sum(row["exact"] for row in rows)]
                counts.extend(sum(row["edits"][e]["both"] for row in rows) for e in edits)
                self.assertIn(f"|{label}|{window} / {48*len(rows):,}|"+"|".join(map(str, counts))+"|", lines)

    def test_archived_pair_835584(self):
        import json
        from xml.etree import ElementTree
        from tools.residual.structured_postfit_curve import PRIOR, render, summarize

        digest = "8f1b0f16c94d7f6817b5b2d64ae4d2072865b377ea0156600392cf01b966fd16"
        self.check_postfit_report(835584, digest, 148, (136, 138), (8, 4), (2, 2))
        self.check_transition_report(835584)
        pin, summaries = summarize(835584)
        self.assertEqual(pin, digest)
        svg = render(summaries)
        self.assertEqual(svg, PRIOR.with_name("curve835584.svg").read_text())
        ticks = [e for e in ElementTree.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")
                 if e.get("text-anchor") == "middle" and e.get("font-size") == "14"]
        self.assertEqual((ticks[0].text, ticks[-1].text), ("147,456", "835,584"))
        xs = [float(e.get("x")) for e in ticks]
        self.assertGreaterEqual(min(b-a for a, b in zip(xs, xs[1:])), 88)
        lines = PRIOR.with_name("FIT8704.md").read_text().splitlines()
        for label, source in (("Setup and resume", "startup"), ("Training", "updates"),
                              ("Other elapsed", "other"), ("Preparation", "prepare"),
                              ("Archive", "archive")):
            self.assertIn("|"+label+"|"+"|".join(f"{cost[source]:.3f}" for cost, _ in summaries)+"|", lines)
        blocks = [json.loads(PRIOR.with_name(f"pair{s}.json").read_bytes())["runs"]
                  for s in range(147456, 835585, 49152)]
        for label, arm, (cost, points), final, edits in zip(
                ("Teaching", "Full tuning"), zip(*blocks, strict=True), summaries, ((6143, 0, 11), (6144, 2, 12)),
                ((1, 1, 17), (3, 2, 17)), strict=True):
            self.assertEqual(len(points), 15)
            self.assertEqual(cost["positions"], 668467200)
            end = arm[-1]["rows"][-1]
            self.assertEqual((points[-1]["fit"], end["top_row"], end["unique"]), final)
            self.assertEqual(end["stop"], 48)
            for window, group in (("Cumulative", arm), ("Latest", arm[-1:])):
                rows = [row for run in group for row in run["rows"]]
                counts = [sum(row["exact"] for row in rows)]
                counts.extend(sum(row["patches"][k][metric] for row in rows)
                              for k, metric in (("support", "exact"), ("wrong", "exact"),
                                                ("support", "rescued"), ("support", "lost")))
                self.assertEqual(counts[0]+counts[3]-counts[4], counts[1])
                self.assertIn(f"|{label}|{window} / {48*len(rows):,}|"+"|".join(map(str, counts))+"|", lines)
            self.assertEqual(tuple(sum(row["edits"][k]["both"] for row in arm[-1]["rows"])
                                   for k in ("key", "order", "irrelevant")), edits)

    def test_archived_pair_884736(self):
        self.check_postfit_report(
            884736, "b1f3b01eae69825f0848c247303bd716983185526b34708c8a40e8f379945e26",
            156, (144, 146), (5, 3), (2, 2),
        )
        self.check_transition_report(884736)
        self.check_registered_window(884736)
        import json
        from tools.residual.structured_postfit_curve import PRIOR

        arms = json.loads(PRIOR.with_name("pair884736.json").read_bytes())["runs"]
        for arm, counts in zip(arms, ((40, 20), (16, 21)), strict=True):
            rows = arm["rows"]
            self.assertEqual(tuple(sum(t["patches"]["support"][k] for t in rows)
                                   for k in ("rescued", "lost")), counts)
            self.assertEqual([rows[-1][k] for k in ("unique", "stop", "top_row")], [12, 48, 2])

    def test_archived_pair_933888(self):
        self.check_postfit_report(
            933888, "b70f34b9b8f621f1424e9c87dcb8bcef975ecd9c6cb991eac2eeefb8f1cfef18",
            164, (152, 154), (8, 4), (3, 3),
        )
        self.check_transition_report(933888)
        self.check_registered_window(933888)
        import json
        from tools.residual.structured_postfit_curve import PRIOR

        lines = PRIOR.with_name("FIT9728.md").read_text().splitlines()
        blocks = [json.loads(PRIOR.with_name(f"pair{s}.json").read_bytes())["runs"] for s in (884736, 933888)]
        for label, runs, expected in zip(("Teaching", "Full tuning"), zip(*blocks, strict=True),
                                         ((23, 23, 0, 5), (22, 33, 1, 6)), strict=True):
            latest = runs[-1]["rows"]
            end = latest[-1]
            self.assertEqual((*[sum(r["patches"]["support"][k] for r in latest) for k in ("rescued", "lost")],
                              end["top_row"], end["patches"]["wrong"]["exact"]), expected)
            self.assertEqual((end["stop"], end["unique"]), (48, 12))
            counts = [sum(r["fit"] for r in latest), sum(r["exact"] for r in latest)]
            counts.extend(sum(r["edits"][key]["both"] for r in latest)
                          for key in ("key", "relation", "needed", "order", "ids", "irrelevant", "alternative"))
            self.assertIn("|"+label+" latest|"+"|".join(map(str, counts))+"|", lines)
            rows = [r for run in runs for r in run["rows"]]
            totals = [sum(r["exact_change"][k] for r in rows) for k in ("retained", "lost", "gained")]
            totals.extend(sum(r["patches"][k]["exact"] for r in rows) for k in ("support", "wrong"))
            totals.extend(sum(r["edits"][k]["flips"] for r in rows) for k in ("key", "order"))
            self.assertIn("|"+label+"|"+"|".join(map(str, totals))+"|", lines)

    def check_registered_window(self, end):
        import json
        from tools.residual.structured_postfit_curve import PRIOR

        lines = PRIOR.with_name(f"FIT{end//96}.md").read_text().splitlines()
        blocks = [json.loads(PRIOR.with_name(f"pair{s}.json").read_bytes())["runs"]
                  for s in range(884736, end+1, 49152)]
        for label, arm in zip(("Teaching", "Full tuning"), zip(*blocks, strict=True), strict=True):
            rows = [r for run in arm for r in run["rows"]]
            self.assertEqual(len(rows), (end-835584)//6144)
            counts = [sum(r["fit"] for r in rows), sum(r["exact"] for r in rows)]
            counts.extend(sum(r["edits"][e]["both"] for r in rows)
                          for e in ("key", "relation", "needed", "order", "ids", "irrelevant", "alternative"))
            self.assertIn("|"+label+"|"+"|".join(map(str, counts))+"|", lines)

    def test_archived_pair_983040(self):
        self.check_postfit_report(
            983040, "2e4d6ba72e1cdc7400699e5d11dcc4d15e3116ae8fdaba66f9c630cd6c77801f",
            172, (160, 162), (3, 1), (2, 3),
        )
        self.check_transition_report(983040)
        self.check_registered_window(983040)
        self.check_edit_window(983040)

    def check_edit_window(self, end):
        import json
        from tools.residual.structured_edit_retention import report
        from tools.residual.structured_postfit_curve import PRIOR

        lines = PRIOR.with_name(f"FIT{end//96}.md").read_text().splitlines()
        blocks = [json.loads(PRIOR.with_name(f"pair{s}.json").read_bytes())["runs"]
                  for s in range(884736, end+1, 49152)]
        for label, runs in zip(("Teaching", "Full tuning"), zip(*blocks, strict=True), strict=True):
            rows = [r for run in runs for r in run["rows"]]
            latest = rows[-8:]
            hits = [sum(r[k] for r in latest) for k in ("fit", "exact")]
            hits.extend(sum(r["edits"][k]["both"] for r in latest)
                        for k in ("key", "relation", "needed", "order", "ids", "irrelevant", "alternative"))
            self.assertIn("|"+label+" latest|"+"|".join(map(str, hits))+"|", lines)
            totals = [sum(r["exact_change"][k] for r in rows) for k in ("retained", "lost", "gained")]
            totals.extend(sum(r["patches"][k]["exact"] for r in rows) for k in ("support", "wrong"))
            totals.extend(sum(r["edits"][k]["flips"] for r in rows) for k in ("key", "order"))
            self.assertIn("|"+label+"|"+"|".join(map(str, totals))+"|", lines)
            for sample in (latest, rows):
                changes = [sum(r["patches"]["support"][k] for r in sample) for k in ("rescued", "lost")]
                self.assertIn(f"|{label}|{len(sample)}|{changes[0]}|{changes[1]}|", lines)
        for item in report(end):
            if item["edit"] in ("key", "order", "relation", "needed"):
                keys = ("branch", "edit", "flips", "wrong_min", "wrong_max", "retained_min", "retained_max")
                self.assertIn("|"+"|".join(str(item[k]) for k in keys)+"|", lines)

    def test_archived_pair_1032192(self):
        from tools.residual.structured_postfit_curve import PRIOR, render, summarize

        digest = "5fd352f03a489cb5786183c0561d0171136045df90f02a9f18df6ade6defebc6"
        self.check_postfit_report(1032192, digest, 180, (168, 170), (5, 2), (3, 2))
        self.check_transition_report(1032192)
        self.check_registered_window(1032192)
        self.check_edit_window(1032192)
        pin, stats = summarize(1032192)
        self.assertEqual(pin, digest)
        self.assertEqual(render(stats), PRIOR.with_name("curve1032192.svg").read_text())
        lines = PRIOR.with_name("FIT10752.md").read_text().splitlines()
        for label, (cost, points) in zip(("Teaching", "Full tuning"), stats, strict=True):
            self.assertEqual(len(points), 19)
            self.assertEqual(cost["positions"], 825753600)
            fields = ("updates", "startup", "other", "prepare", "archive")
            self.assertIn("|"+label+"|"+"|".join(f"{cost[k]:.3f}" for k in fields)+"|", lines)
