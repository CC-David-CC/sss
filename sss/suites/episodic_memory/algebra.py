"""One finite read algebra with three reversible surface forms."""

import json
import re
import sqlite3
from functools import lru_cache
from typing import NamedTuple

from .worlds import PROJECTS, SCHEMAS, World

MODES = ("sql", "packet", "compact")
LIMIT = 3


class Action(NamedTuple):
    op: str
    arg: int


def definitions(schema):
    """Operator, argument domain, SQL, packet fields, compact expression."""
    table, key, session, prior, time, who, kind, text = SCHEMAS[schema]
    ids, rooms = range(1, 25), range(1, 6)
    desc = f"ORDER BY {time} DESC, {key} DESC LIMIT 1"
    for op, col in (("read", text), ("actor", who), ("link", prior)):
        yield (op, ids, f"SELECT {col} FROM {table} WHERE {key} = ?",
               {"op": "select", "field": col, "where": [key, "=", "?"]}, f"GET {col} ID ?")
    yield ("after", range(1, 48), f"SELECT COUNT(*) FROM {table} WHERE {time} > ?",
           {"op": "count", "where": [time, ">", "?"]}, "COUNT AFTER ?")
    yield ("either", rooms, f"SELECT COUNT(*) FROM {table} WHERE {session} = ? OR {who} = 'mia'",
           {"op": "count", "or": [[session, "=", "?"], [who, "=", "mia"]]}, "COUNT SESSION ? OR ACTOR mia")
    yield ("last", rooms, f"SELECT {text} FROM {table} WHERE {session} = ? {desc}",
           {"op": "latest", "field": text, "session": "?"}, f"LAST {text} SESSION ?")
    yield ("count", rooms, f"SELECT COUNT(*) FROM {table} WHERE {session} = ?",
           {"op": "count", "session": "?"}, "COUNT SESSION ?")
    yield ("first", rooms, f"SELECT MIN({time}) FROM {table} WHERE {session} = ?",
           {"op": "min", "field": time, "session": "?"}, f"MIN {time} SESSION ?")
    yield ("parent", ids, f"SELECT p.{text} FROM {table} e JOIN {table} p ON e.{prior} = p.{key} WHERE e.{key} = ?",
           {"op": "join", "via": prior, "field": text, "id": "?"}, f"JOIN PARENT {text} ID ?")
    yield ("group", rooms, f"SELECT COUNT(*) FROM {table} WHERE {session} = ? GROUP BY {who} "
           f"ORDER BY COUNT(*) DESC, {who} LIMIT 1",
           {"op": "max_count", "group": who, "session": "?"}, f"MAX COUNT BY {who} SESSION ?")
    yield ("nested", rooms, f"SELECT {who} FROM {table} WHERE {time} = "
           f"(SELECT MAX({time}) FROM {table} WHERE {session} = ?)",
           {"op": "at_max", "field": who, "by": time, "session": "?"}, f"GET {who} AT MAX {time} SESSION ?")
    yield ("search", range(1, 5), f"SELECT {text} FROM {table} WHERE {key} IN "
           f"(SELECT rowid FROM terms WHERE terms MATCH ?) {desc}",
           {"op": "latest", "match": "?"}, "SEARCH LAST ?")
    yield ("current", rooms, f"SELECT {text} FROM {table} WHERE {session} = ? AND {kind} = 'set' {desc}",
           {"op": "latest", "field": text, "session": "?", "kind": "set"}, f"LAST {text} SESSION ? KIND set")


@lru_cache(maxsize=3)
def catalog(schema):
    plans, names = {}, {m: {} for m in MODES}
    for op, values, sql, packet, compact in definitions(schema):
        for n in values:
            arg = PROJECTS[n-1] if op == "search" else n
            action = Action(op, n)
            # Substitution is for display only. Execution always binds the value.
            forms = dict(sql=sql.replace("?", repr(arg)),
                         packet=json.dumps(packet, separators=(",", ":")).replace('"?"', json.dumps(arg)),
                         compact=compact.replace("?", str(arg)))
            plans[action] = sql, arg, forms
            for mode, expression in forms.items():
                if expression in names[mode]:
                    raise ValueError("Ambiguous memory action")
                names[mode][expression] = action
    return plans, names


def render(action, mode, schema):
    if not isinstance(action, Action) or type(action.arg) is not int:
        raise ValueError("Expected typed action")
    try:
        return catalog(schema)[0][action][2][mode]
    except (KeyError, IndexError) as e:
        raise ValueError("Unregistered plan or representation") from e


def parse(text, mode, schema):
    if type(text) is not str or len(text) > 300 or not text.isascii():
        raise ValueError("Invalid command")
    try:
        return catalog(schema)[1][mode][text]
    except (KeyError, IndexError) as e:
        raise ValueError("Expected one canonical read") from e


class Memory:
    """Private per-world SQLite. The policy receives only a prompt and scalar results."""

    def __init__(self, world):
        if (not isinstance(world, World) or type(world.schema) is not int or world.schema not in range(3)
                or not 1 <= len(world.rows) <= 65536):
            raise ValueError("Invalid world")
        self.schema = world.schema
        self.calls = 0
        db = self._db = sqlite3.connect(":memory:", isolation_level=None)
        table, key, session, prior, time, who, kind, text = SCHEMAS[self.schema]
        try:
            if any(any(type(v) is not int or not 0 <= v <= 1_000_000 for v in r[:4]) or
                   any(type(v) is not str or not re.fullmatch("[a-zA-Z0-9 ]{1,48}", v) for v in r[4:])
                   for r in world.rows):
                raise ValueError("Invalid event")
            db.execute("PRAGMA temp_store=MEMORY")
            db.execute(f"CREATE TABLE {table} ({key} INTEGER PRIMARY KEY, {session} INTEGER, "
                       f"{prior} INTEGER, {time} INTEGER UNIQUE, {who} TEXT, {kind} TEXT, {text} TEXT)")
            db.execute("CREATE VIRTUAL TABLE terms USING fts5(content)")
            db.execute("BEGIN")
            db.executemany(f"INSERT INTO {table} VALUES(?,?,?,?,?,?,?)", world.rows)
            db.execute(f"INSERT INTO terms(rowid,content) SELECT {key},{text} FROM {table}")
            db.execute("COMMIT")
            db.execute("PRAGMA query_only=ON")
            db.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
            db.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 1024)
        except Exception:
            db.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self._db.close()

    def ask(self, command, mode):
        if self.calls >= LIMIT:
            raise ValueError("Query limit reached")
        self.calls += 1
        action = parse(command, mode, self.schema)
        sql, arg, _ = catalog(self.schema)[0][action]
        budget = 4000

        def interrupt():
            nonlocal budget
            budget -= 1
            return int(budget <= 0)

        self._db.set_progress_handler(interrupt, 1000)
        try:
            rows = self._db.execute(sql, (arg,)).fetchmany(2)
        finally:
            self._db.set_progress_handler(None, 0)
        if len(rows) > 1:
            raise ValueError("Expected a scalar")
        return "empty" if not rows or rows[0][0] is None else str(rows[0][0])
