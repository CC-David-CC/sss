import json
import sqlite3
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from sss.suites.episodic_memory.algebra import Action, LIMIT, MODES, Memory, catalog, parse, render
from sss.suites.episodic_memory.game import assess, demonstrate, lessons, play, practice, reference, scan
from sss.suites.episodic_memory.lexicon import commands, IDS, LABEL, packed, units, WIDTH
from sss.suites.episodic_memory.worlds import COMPOSE, SPLITS, STAGES, world
from tools.residual.prepare_memory import build


class Relational(unittest.TestCase):
    def test_registered_reads(self):
        for w in [world("atomic", 0), world("atomic", 1), world("schema", 0)]:
            plans, _ = catalog(w.schema)
            with Memory(w) as db:
                for action in plans:
                    db.calls = 0
                    for mode in MODES:
                        encoded = render(action, mode, w.schema)
                        self.assertEqual(parse(encoded, mode, w.schema), action)
                        self.assertEqual(commands(w.schema, mode)[units(encoded)], encoded)
                        if mode == "packet":
                            self.assertIsInstance(json.loads(encoded), dict)
                        self.assertEqual(db.ask(encoded, mode), scan(w.rows, action))
                    self.assertEqual(db.calls, LIMIT)
                    with self.assertRaises(ValueError):
                        db.ask(encoded, mode)

    def test_bounded(self):
        w = world("atomic", 0)
        with Memory(w) as db:
            self.assertEqual(db._db.execute("PRAGMA query_only").fetchone(), (1,))
            with self.assertRaises(sqlite3.OperationalError):
                db._db.execute("DELETE FROM events")
            for invalid in ("", "SELECT * FROM events", "COUNT SESSION 1 extra"):
                with self.assertRaises(ValueError):
                    db.ask(invalid, "compact")
            self.assertEqual(db.calls, 3)
        for invalid in ("x"*301, "SELECT 1", "COUNT SESSION 0", None):
            with self.assertRaises(ValueError):
                parse(invalid, "sql", 0)
        with self.assertRaises(ValueError):
            render(Action("read", True), "sql", 0)
        for bad in (23, 65537):
            with self.assertRaises(ValueError):
                world("practice", 0, size=bad)

    def test_splits_and_policy(self):
        ids = set()
        for split in SPLITS:
            for i in range(2):
                w = world(split, i)
                self.assertEqual(w, world(split, i))
                self.assertNotIn(w.identity, ids)
                ids.add(w.identity)
                self.assertEqual(w.schema == 2, split in ("schema", "combined"))
                cases = lessons(w)
                skills = COMPOSE if split in ("composition", "combined") else STAGES
                self.assertEqual({r.task.skill for r in cases}, set(skills))
                for r in cases:
                    for mode in MODES:
                        out = play(w, r.task, mode, reference(r, mode))
                        self.assertTrue(out["exact"] and out["correct"] and out["stopped"])
                        self.assertEqual(out["queries"], len(r.steps))
                        row = packed(r, mode)
                        self.assertLessEqual(len(row), WIDTH)
                        self.assertEqual(row[-1], LABEL+IDS["<stop>"])
                        self.assertTrue(all(v < LABEL for v in row[:row.index(IDS["<question_end>"])+1]))
                        self.assertEqual(row.count(IDS["<result>"]), len(r.steps))
                        self.assertEqual(row.count(IDS["<execute>"]+LABEL), len(r.steps))
        with self.assertRaises(ValueError):
            assess(None, "sql", split="practice")
        a = assess(lambda _: ("answer", "unknown"), "compact")
        self.assertEqual(sum(r["exact"] for r in a["skills"].values()), 0)

    def test_temporal_conflict_and_search(self):
        w = world("atomic", 0)
        cases = {t.task.skill: t for t in lessons(w)}
        self.assertEqual(cases["missing"].answer, "unknown")
        self.assertEqual(len(cases["known"].steps), 0)
        self.assertEqual(len(cases["follow"].steps), 2)
        for ordering in (w.rows, w.rows[::-1]):
            with Memory(replace(w, rows=ordering)) as db:
                result = db.ask(render(Action("search", 1), "sql", 0), "sql")
                self.assertEqual(result.split()[0], "Atlas")
                latest = max((r for r in ordering if r.session == 1 and r.kind == "set"), key=lambda r: r.time)
                self.assertEqual(db.ask(render(Action("current", 1), "sql", 0), "sql"), latest.content)
        reversed_w = replace(w, rows=w.rows[::-1])
        with Memory(reversed_w) as db:
            for t in cases.values():
                self.assertEqual(t, demonstrate(reversed_w, t.task, db))

    def test_stop_and_recovery(self):
        w = world("atomic", 0)
        r = next(t for t in lessons(w) if t.task.skill == "follow")
        guessed = play(w, r.task, "sql", lambda _: ("answer", r.answer))
        self.assertTrue(guessed["correct"] and guessed["premature"])
        self.assertFalse(guessed["exact"])
        loop = play(w, r.task, "sql", lambda _: ("action", "bad"))
        self.assertEqual((loop["queries"], loop["errors"], loop["reason"]), (3, 3, "limit"))
        fallback = {len(t.steps) for i in range(24) for t in lessons(world("practice", i))
                    if t.task.skill == "fallback"}
        self.assertEqual(fallback, {1, 2})

    def test_sharding(self):
        self.assertEqual(list(practice(7, 31)), list(practice(0, 32))[7:31])
        with TemporaryDirectory() as dest:
            path = Path(dest)
            left, right = (build(path/name, 0, 32) for name in ("left", "right"))
            self.assertEqual(left["modes"], right["modes"])
            self.assertEqual(left["worlds"], right["worlds"])
            self.assertLess(left["modes"]["compact"]["tokens"], left["modes"]["sql"]["tokens"])
            self.assertGreater(left["modes"]["packet"]["tokens"], left["modes"]["sql"]["tokens"])
            with self.assertRaises(FileExistsError):
                build(path/"left", 0, 32)
