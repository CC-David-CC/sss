"""Compare all Level 0 skills without converting rotating panels into retention."""

import argparse
import csv
from io import StringIO
import json
from pathlib import Path

from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.levels import catalog
from sss.suites.ascii_school.precision_path import SEEDS as DENSE_SEEDS
from sss.suites.ascii_school.residual_report import require
from .audit_dense3072 import audit
from .dense_windows import summary
from .t3_receipt import SEEDS
from .t3_round32 import verify


BASE = Path(__file__).resolve().parents[2] / "docs" / "residual"
DENSE = BASE / "dense3072"
T3 = BASE / "t3-r32"
OUT = BASE / "study-30m"
# Launch through the last save, in seed order. Training-only seconds omit scoring and saves.
WALL = {2: (2145, 2164, 2151), 3: (2601, 2614, 2608)}
EVENTS = ("new_kept", "new_lost", "persistent", "recovered", "late", "lost_since_start")


def rate(hits, seconds):
    """One skill's contribution per 1,000 seconds of the full 21-skill continuation."""
    require(type(hits) is int and hits >= 0 and type(seconds) is int and seconds > 0,
            "Invalid rate input")
    return f"{hits*1000/seconds:.6f}"


def dense_rows():
    """Replay the existing audits and both 64-round windows from the round records."""
    audit(DENSE)
    with (DENSE / "skills.csv").open(newline="") as stream:
        rows = list(summary(csv.DictReader(stream), 3072))
    with (DENSE / "windows.csv").open(newline="") as stream:
        published = list(csv.DictReader(stream))
    require([{k: str(v) for k, v in r.items()} for r in rows] == published,
            "Different dense windows")
    return rows


def attribution(run, seconds):
    """Separate 16→24 gains still present at 32 from gains lost by 32."""
    rounds = run["rounds"]
    require([r["round"] for r in rounds] == list(range(17, 33)), "Incomplete continuation")
    sizes = catalog()["baseline"]["by_skill"]
    require(set(sizes) == set(SKILLS) and sum(sizes.values()) == 675, "Changed Level 0")
    for skill in sorted(sizes):
        scores = [r["skills"]["ascii."+skill] for r in rounds]
        require(all(r["total"] == 8 and r["frozen"] == sizes[skill]
                    and all(type(r[k]) is int and 0 <= r[k] <= 8 for k in ("fresh", "familiar"))
                    for r in scores), "Invalid panel")
        outcomes = {k: run["retention"][k]["skills"][skill] for k in EVENTS}
        require(all(type(v) is int and v >= 0 for v in outcomes.values()), "Invalid count")
        correct = sum(outcomes[k] for k in ("new_kept", "persistent", "recovered", "late"))
        initial = outcomes["persistent"]+outcomes["recovered"]+outcomes["lost_since_start"]
        acquired = outcomes["new_kept"]+outcomes["new_lost"]
        overlap = scores[7]["exact"]-acquired-outcomes["persistent"]
        require(0 <= overlap <= outcomes["lost_since_start"]
                and initial+acquired+outcomes["late"] <= sizes[skill]
                and correct == scores[-1]["exact"], "Incompatible fixed-case counts")
        yield dict(seed=run["seed"], k=run["k"], skill=skill, seconds=seconds,
                   rotating_n=8*len(rounds), fresh=sum(s["fresh"] for s in scores),
                   familiar=sum(s["familiar"] for s in scores), fixed_n=sizes[skill],
                   fixed_16=initial,
                   fixed_24=scores[7]["exact"], fixed_32=correct, **outcomes,
                   kept_per_1000s=rate(outcomes["new_kept"], seconds),
                   gone_per_1000s=rate(outcomes["lost_since_start"], seconds))


def continuations():
    clock = " versus ".join(f"{a:,}, {b:,} and {c:,}"+(" seconds" if k == 2 else "")+f" for K{k}"
                            for k, (a, b, c) in WALL.items())
    require("Launch through the final save took "+clock+"." in (T3 / "README.md").read_text(),
            "Different elapsed times")
    rows = []
    for run in verify(json.loads((T3 / "r32.json").read_bytes()))["runs"]:
        duration = WALL[run["k"]][SEEDS.index(run["seed"])]
        rows.extend(attribution(run, duration))
    return rows


def direction(a, b):
    return "↑" if b > a else "↓" if b < a else "="


def compare_rates(x, y):
    """Compare unrounded rates. The two whole-run clocks can differ by seed."""
    return direction(x["new_kept"]*y["seconds"], y["new_kept"]*x["seconds"])


def comparison(windows, branches):
    """Give fresh denominators per study and keep the three paired directions visible."""
    dense = {(r["seed"], r["skill"]): r for r in windows}
    arms = {(r["seed"], r["skill"], r["k"]): r for r in branches}
    require(len(dense) == len(windows) and set(dense) == {(s, m) for s in DENSE_SEEDS for m in SKILLS}
            and len(arms) == len(branches)
            and set(arms) == {(s, m, k) for s in SEEDS for m in SKILLS for k in WALL},
            "Missing, unexpected or repeated skill")
    for skill in sorted(SKILLS):
        d = [dense[s, skill] for s in DENSE_SEEDS]
        pairs = [(arms[s, skill, 2], arms[s, skill, 3]) for s in SEEDS]
        require(all(x["end"] == 3072 and x["fresh_denominator"] == x["familiar_denominator"] == 512
                    for x in d), "Different dense exposure")
        require(all(x["rotating_n"] == y["rotating_n"] == 128 and x["fixed_n"] == y["fixed_n"]
                    for x, y in pairs), "Unmatched support")
        require(all(x["seconds"] == WALL[x["k"]][SEEDS.index(x["seed"])]
                    for pair in pairs for x in pair), "Wrong continuation clock")
        item = dict(skill=skill, dense_n=sum(x["fresh_denominator"] for x in d),
                    dense_prior=sum(x["fresh_prior"] for x in d),
                    dense_fresh=sum(x["fresh_current"] for x in d),
                    dense_familiar=sum(x["familiar_current"] for x in d),
                    change="".join(direction(x["fresh_prior"], x["fresh_current"]) for x in d),
                    t3_n=sum(x["rotating_n"] for x, _ in pairs),
                    fixed_n=sum(x["fixed_n"] for x, _ in pairs))
        for k, group in zip((2, 3), zip(*pairs), strict=True):
            for name in ("fresh", "familiar", "new_kept", "new_lost", "lost_since_start"):
                item[f"k{k}_{name}"] = sum(x[name] for x in group)
        item["fresh_direction"] = "".join(direction(x["fresh"], y["fresh"]) for x, y in pairs)
        item["kept_rate_direction"] = "".join(compare_rates(x, y) for x, y in pairs)
        yield item


def encode(rows):
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def export():
    windows, branches = dense_rows(), continuations()
    return {"by-seed.csv": encode(branches), "by-skill.csv": encode(list(comparison(windows, branches)))}


def emit(folder, data, write=False):
    files = {folder/name: content for name, content in data.items()}
    if write:
        require(all(not p.exists() and not p.is_symlink() for p in files), "Existing report")
        folder.mkdir(exist_ok=True)
        for path, content in files.items():
            with path.open("xb") as stream:
                stream.write(content)
    for path, content in files.items():
        require(not path.is_symlink() and path.read_bytes() == content, f"Changed {path.name}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    emit(OUT, export(), args.write)
    print("Verified 21 skills, 63 dense windows and 126 T3 skill histories")
