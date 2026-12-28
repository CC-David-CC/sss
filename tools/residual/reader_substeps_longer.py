"""Measure delayed transfer on complete original-reader histories beyond 147,456."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_ba_diagnostic import locations
from .reader_substeps import require
from .reader_substeps_lag import FIRST, STEP, classify
from .reader_substeps_lag_groups import ROOT, histories as original
from .reader_substeps_lag_loss import (MEASURES, PANELS, SKILLS, csv_bytes, direction,
                                       frequency, losses, panels, results)

PLAN = "12a6f17226a8e086394f24c7b78b03651385f239f649bc39e4614f83d4f5ca7e"
BASE = 147_456
ENDS = (196_608, 245_760)


def dates(steps):
    return " ".join(map(str, steps))


def trajectory(points, end):
    """Classify every pair. A break remains in the record even after recovery."""
    steps = list(range(FIRST, end+1, STEP))
    require(type(end) is int and end in ENDS and list(points) == steps
            and all(type(t) is int for t in points), "Missing or unordered boundaries")
    for p, f in points.values():
        require(type(p) is type(f) is int and 0 <= p <= 2304 and 0 <= f <= 1728,
                "Invalid counts")
    official = classify({t: points[t] for t in steps if t <= BASE}, BASE)
    fit = [t for t, (p, _) in points.items() if p >= 2189]
    high = [t for t, (_, f) in points.items() if f >= 1556]
    first = fit[0] if fit else None
    level = None if not fit else ("low" if points[first][1] < 432 else
                                  "high" if first in high else "intermediate")
    prior = [t for t in high if first and t < first]
    acquired = [t for t in fit if t in high]
    pairs = [t for t in acquired if t-STEP in acquired]
    post = [t for t in pairs if t-STEP > first]
    breaks = [t for t in steps if first and t > first and t not in fit]
    drops = [t for t in steps if post and t > post[0] and t not in acquired]
    eligible = level == "low" and not prior
    qualifying = [t for t in post if eligible and (not breaks or breaks[0] > t)]
    require((BASE in qualifying) == official["qualified"], "Changed original outcome")
    dates_seen = [t for t in qualifying if t >= BASE]
    if dates_seen:
        if dates_seen[-1] < end:
            status = "faltered"
        elif any(t-STEP not in qualifying for t in dates_seen[1:]):
            status = "recovered"
        elif BASE in dates_seen:
            status = "already present"
        else:
            status = "later"
    else:
        status = "unobserved" if eligible else "outside low-at-fit criterion"
    return dict(first_fit=first, fresh_at_fit=points[first][1] if first else None,
                level=level, first_high=high[0] if high else None, earlier_high=dates(prior),
                first_joint=acquired[0] if acquired else None, all_confirmations=dates(pairs),
                fit_breaks=dates(breaks), fit_recovered=dates(t for t in fit if t-STEP in breaks),
                first_post_fit_start=post[0]-STEP if post else None,
                first_post_fit_confirmation=post[0] if post else None,
                confirmation_lag=post[0]-first if post else None,
                later_drops=dates(drops), post_fit_confirmations=dates(post),
                current_joint_pair=int(end in pairs), original_qualified=int(official["qualified"]),
                qualifying_since_base=dates(dates_seen), qualified=int(end in qualifying), status=status)


def extremes(readings):
    """Retain every tied interval. An absent direction has no magnitude."""
    out = []
    for seed, task, lower, sign in product(SEEDS, SKILLS, (FIRST, BASE), (-1, 1)):
        group = [x for x in readings if (x["seed"], x["panel"], x["orders"]) == (seed, "fresh", task)
                 and x["anchor"] >= lower]
        require(group, "Missing comparison")
        best = max(sign*x["original_change"] for x in group)
        matches = [x for x in group if best > 0 and x["original_change"] == sign*best]
        out.append(dict(seed=seed, orders=task, from_step=lower,
                        direction="rise" if sign > 0 else "fall", n=SKILLS[task],
                        delta=sign*best if matches else None, ties=len(matches),
                        intervals=dates(f"{x['anchor']}-{x['next_step']}" for x in matches)))
    return out


def gates(changes):
    """Two separate panel checks, requiring retained successes rather than totals."""
    answer = []
    for seed, task in product(SEEDS, SKILLS):
        pair = {}
        for row in changes:
            if (row["seed"], row["orders"]) != (seed, task):
                continue
            t, p = row["next_step"], row["panel"]
            require(p in PANELS and p not in pair.setdefault(t, {}), "Invalid or duplicate strict panel")
            num = row["strict_retained"]
            require(type(num) is int and 0 <= num <= SKILLS[task], "Invalid retained count")
            pair[t][p] = num
        require(pair and max(pair) in ENDS and sorted(pair) == list(range(FIRST+STEP, max(pair)+1, STEP))
                and all(set(b) == set(PANELS) for b in pair.values()), "Incomplete retained gate")
        cutoff = (9*SKILLS[task]+9)//10
        passed = [t for t in sorted(pair) if min(pair[t].values()) >= cutoff]
        lost = [t for t in sorted(pair) if t-STEP in passed and t not in passed]
        end = max(pair)
        answer.append(dict(seed=seed, orders=task, denominator=SKILLS[task], cutoff=cutoff,
                           first_pass=passed[0] if passed else None, all_passes=dates(passed),
                           breaks=dates(lost), final=int(end in passed), **pair[end]))
    return answer


def history(seed, blocks, end):
    """Recheck the full chain, including the transitions across both old horizons."""
    steps = range(FIRST, end+1, STEP)
    require(type(seed) is int and seed in SEEDS and type(end) is int and end in ENDS
            and len(blocks) == len(steps), "Wrong history")
    refs, points = {}, {}
    for block, t in zip(blocks, steps, strict=True):
        d, last = block["design"], block["rows"][-1]
        require(d["seed"] == seed and d["arch"] == "packet" and d["schedule"] == "staged"
                and d["mini"] is False and d.get("stream", seed) == seed and d.get("phase", 0) == 0
                and d["start"] == t-STEP and last["step"] == t and d["parameters"] == 30_451_712,
                "Different block identity")
        if t > FIRST:
            parent = refs[t-STEP]
            require(d["parent"] == parent["sha256"] and d["boundary"] == parent["rows"][-1]["model"],
                    "Discontinuous checkpoint or model")
        refs[t] = block
        points[t] = tuple(last["scores"][p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                          for p in ("practice", "fresh"))
    require(len({b["sha256"] for b in blocks}) == len(steps), "Repeated checkpoint")
    return refs, points


def pre_signal(index, seed, step):
    """Each predictor is frozen before the following training block begins."""
    a, b = [losses(index[t]) for t in (step-STEP, step)]
    row = dict(seed=seed, anchor=step, next_step=step+STEP)
    for name in MEASURES:
        diff = b[name]-a[name]
        row.update({name+"_prior": a[name], name: b[name], name+"_difference": diff,
                    name+"_direction": direction(diff)})
    return row


def readings(seed, index):
    """Keep the original measurements, the native top rows and their joint count."""
    before = {}
    for step, ref in index.items():
        scores = ref["rows"][-1]["scores"]
        for split in ("practice", *PANELS):
            for skill, n in SKILLS.items():
                if split == "practice":
                    n = 2304 if skill == "familiar" else 768
                cell = scores[split]["native"]["cells"][skill]
                path = locations(cell, "native")
                last = cell["stages"][-1]
                row = dict(seed=seed, step=step, panel=split, orders=skill, n=n, stop=last["stop"],
                           original=last["exact"], strict=last["strict"], first=path["first"],
                           second=path["second"], both=path["both"], joint=path["exact_both"])
                require(cell["membership"] == dict(n=n, strict=row["strict"])
                        and all(type(row[k]) is int and 0 <= row[k] <= n
                                for k in ("stop", "original", "strict", "first", "second", "both", "joint"))
                        and row["strict"] <= row["original"] <= row["stop"]
                        and row["joint"] <= min(row["original"], row["both"])
                        and row["both"] <= min(row["first"], row["second"]), "Invalid panel")
                retained = lost = gained = None
                if (split, skill) in before:
                    retained, lost, gained = (cell["change"][k] for k in ("retained", "lost", "gained"))
                    require(all(type(x) is int and x >= 0 for x in (retained, lost, gained))
                            and retained+lost == before[split, skill] and retained+gained == row["strict"]
                            and retained+lost+gained <= n, "Different group counts")
                before[split, skill] = row["strict"]
                yield dict(**row, retained=retained, lost=lost, gained=gained)


def analyze(runs, end):
    require(set(runs) == set(SEEDS), "Need all original histories")
    curves, acquisition, changes, signals, forecast = [], [], [], [], []
    for seed in SEEDS:
        refs, points = history(seed, runs[seed], end)
        summary = trajectory(points, end)
        acquisition.append(dict(seed=seed, end=end, **summary))
        curves.extend(readings(seed, refs))
        for t in range(FIRST, end, STEP):
            a, b = (panels(refs[u]) for u in (t, t+STEP))
            if t >= BASE:
                signal = pre_signal(refs, seed, t)
                recent = range(t-STEP, t+1, STEP)
                until_now = [u for u in points if u <= t]
                fit = next((u for u in until_now if points[u][0] >= 2189), None)
                interruptions = [u for u in until_now if fit and u > fit and points[u][0] < 2189]
                signal.update(practice=points[t][0], fresh=points[t][1], first_fit=fit,
                              fit_breaks=dates(interruptions),
                              current_pair=int(all(points[u][0] >= 2189 and points[u][1] >= 1556
                                                   for u in recent)),
                              ever_pair=int(any(int(k) <= t for k in summary["all_confirmations"].split())))
                signals.append(signal)
            for p, (skill, n) in product(PANELS, SKILLS.items()):
                change = dict(seed=seed, panel=p, orders=skill, anchor=t, next_step=t+STEP,
                              **results(a[p][skill], b[p][skill], n))
                changes.append(change)
                if t >= BASE:
                    forecast.append(dict(**change, answer_direction=signal["answer_direction"],
                                         objective_direction=signal["objective_direction"]))
    return dict(acquisition=acquisition, readings=curves, changes=changes, strict=gates(changes),
                extremes=extremes(changes), signals=signals, forecasts=forecast, frequencies=frequency(forecast))


def cohort(end):
    from .reader_substeps_longer_check import verify
    require(end in ENDS and type(end) is int, "Unregistered milestone")
    runs = original(BASE)
    for seed, blocks in runs.items():
        for step in range(BASE+STEP, end+1, STEP):
            run = json.loads((ROOT/f"longer-{seed}-{step}.json").read_bytes())
            blocks.append(verify(run, blocks[-1]))
    return runs


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("end", type=int, choices=ENDS)
    cli.add_argument("--out", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    require(sha256((ROOT.parents[1]/"SUBSTEPS-LONGER.md").read_bytes()).hexdigest() == PLAN,
            "Different longer study")
    folder = args.out or ROOT/f"longer-{args.end}"
    tables = analyze(cohort(args.end), args.end)
    if args.write:
        folder.mkdir(exist_ok=True)
        require(all(not (folder/(key+".csv")).exists() for key in tables), "Existing report")
    for key, rows in tables.items():
        data = csv_bytes(rows)
        path = folder/(key+".csv")
        if args.write:
            with path.open("xb") as f:
                f.write(data)
        require(data == path.read_bytes(), "Different "+key)
        print(key, len(rows), sha256(data).hexdigest())


if __name__ == "__main__":
    main()
