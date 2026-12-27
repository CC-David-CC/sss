"""Post-hoc instruction-preserving scores from verified two-call controller decisions."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import bank, block, program
from sss.suites.ascii_school.learned.diagnose import need, NAMES
from sss.suites.ascii_school.learned.grading import groups, judge
from sss.suites.ascii_school.learned.statistics import report_change

ROOT = Path(__file__).resolve().parents[3]/"docs/residual/learned-composition"
SAME = ("original", "key", "order")


@lru_cache(maxsize=6)
def validated_bank(split, binary):
    need(split in ("practice", "validation", "fresh"), "No confirmation data in development")
    episodes = bank(split, binary=binary)
    pins = json.loads((ROOT/"banks.json").read_bytes())
    need(digest(episodes) == pins[f"{'binary' if binary else 2}/{split}"], "Unmatched tables")
    return episodes


def instruction_flags(episodes, records, events, scores):
    """Regrade the recorded paths. Group membership comes from SSS, not the report labels."""
    flags, totals = {}, {}
    need(len(events) == 6*len(records), "Missing sequence")
    for i, ((gid, views), (rid, ref)) in enumerate(zip(groups(episodes), records.items(), strict=True)):
        need(gid == rid and gid[2] == gid[3] and len(views) == 6, "Mismatched group")
        keep = tuple(name for name, (_, _, seq, _) in zip(NAMES, views, strict=True)
                     if program(seq) == gid[2])
        need(keep == SAME, "Changed instruction set")
        cells = {}
        for j, (name, (t, key, seq, _)) in enumerate(zip(NAMES, views, strict=True)):
            trace = events[i*6+j]
            need(1 <= len(trace) <= 2 and all(len(event) == 10 and event[0] == 1 for event in trace),
                 "Malformed trace")
            cells[name] = judge(episodes[t], key, seq, trace)["path"]
        need(cells["original"] == ref["original"] and all(cells.values()) == ref["strict"],
             "Changed registered score")
        totals.setdefault(gid[2], Counter()).update(cells)
        flags[gid] = all(cells[name] for name in keep)
    for op, row in totals.items():
        need(all(scores[op]["path_"+name] == row[name] for name in NAMES), "View totals disagree")
    return flags


def outcomes(earlier, later, arm):
    """Aggregate matched groups only, retaining the historical six-view denominator."""
    need(earlier and earlier.keys() == later.keys(), "Mismatched panels")
    trained = set(map(program, block("balanced" if arm == "curriculum" else arm)))
    ops = sorted({gid[2] for gid in earlier})
    need(len(ops) == (4 if arm == "binary" else 16), "Missing programs")
    result = {}
    for name, seqs in [(op, {op}) for op in ops]+[("familiar", trained), ("held", set(ops)-trained)]:
        a, b = ({k: v for k, v in source.items() if k[2] in seqs} for source in (earlier, later))
        result[name] = dict(n=len(a), before=sum(a.values()), after=sum(b.values()),
                            change=report_change(a, b, detailed=True))
    return result
