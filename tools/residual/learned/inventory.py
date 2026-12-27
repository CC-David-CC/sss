"""Offline allocation inventory. No requests, inference, model loads or queue writes."""

import argparse
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.curriculum import MODES, READINGS, SEEDS, feasible
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import put, sha

from sss_integration.learned.controller import SETTINGS
from sss_integration.learned.screen import validate
from .online import PANELS, PAYLOADS, REFERENCE, ROOT, consolidate, pin_config


def registered():
    """Use the reducer's full missing-cell list. Keep every arm including failed learners."""
    rows = [tuple(r) for r in consolidate({})["pending"]]
    need(len(rows) == len(set(rows)) == 38, "Incomplete comparison set")
    for arm, step, bundle, length in rows:
        validate(bundle, arm, length, step)
    return rows


def phase(tag):
    arm, _, bundle, _ = tag
    if arm == "binary":
        return "E2"
    if arm == "curriculum":
        return "E5-trained"
    if bundle.startswith("depth"):
        return "E5-zero-shot"
    return "E3" if bundle in ("supplied", "learned") else "E4"


def budget(tag):
    """A call generates a symbol and then a stop. Illegal or early actions can cost less."""
    arm, _, bundle, length = tag
    channels = len(PAYLOADS[bundle]) + int(arm == "binary" and bundle == "learned")
    if bundle.startswith("depth"):
        n = 12 * 12 * len(feasible(length))
    else:
        n = (48 * 4 if arm == "binary" else 12 * 16) * 12
    return dict(phase=phase(tag), groups=n, views=6, modes=channels,
                max_calls=n * 6 * length * channels)


def validate_training(row, seed, arm, parent, all_rows, freeze):
    start = freeze["seeds"][str(seed)]
    need(row["arm"] == arm and row["seed"] == seed and row["reader_parameters"] == 30451712
         and row["controller_parameters"] == freeze["controller_parameters"]
         and row["matched_order"] == start["requests_by_arm"][arm]
         and row["cost"]["presentations"] == start["examples_per_arm"]
         and row["cost"]["updates"] == 12288, "Wrong controller training")
    models = row["models"]
    need(sorted(map(int, models)) == list(READINGS) and
         all(sha(m["pin"]) and sha(m["model"]) and m["code"] == freeze["source_digest"]
             for m in models.values()), "Partial controller or unregistered source")
    if arm == "curriculum":
        old = all_rows[f"{seed}-balanced"]["models"][str(READINGS[-1])]
        need(row["parent"] == old["pin"] and models["0"]["model"] == old["model"],
             "Wrong curriculum fork")
    else:
        need(row["parent"] == parent["checkpoint"] and models["0"]["model"] == start["initial_model"],
             "Wrong controller initialization")


def inventory(runs, *, final=False):
    """Bind requests to exact controller states. The confirmation release is indivisible."""
    freeze = json.loads((ROOT/"controller.json").read_bytes())
    parents = json.loads((ROOT/"parents.json").read_bytes())[18:]
    banks = json.loads((ROOT/"banks.json").read_bytes())
    need(tuple(p["seed"] for p in parents) == SEEDS and list(READINGS) == freeze["readings"],
         "Unexpected seed or horizon")
    tags = registered()
    expected = {f"{s}-{arm}" for s in SEEDS for arm in MODES}
    need(set(runs) <= expected and (not final or set(runs) == expected),
         "Confirmation needs all twelve controllers")
    reservations = {}
    for parent in parents:
        seed = parent["seed"]
        for arm in MODES:
            if (key := f"{seed}-{arm}") in runs:
                validate_training(runs[key], seed, arm, parent, runs, freeze)
        for split in (("confirm",) if final else PANELS):
            for tag in tags:
                arm, step, bundle, length = tag
                model = None
                if bundle not in REFERENCE:
                    policy = runs.get(f"{seed}-{arm}")
                    if policy is None:
                        continue
                    model = policy["models"][str(step)]
                config = dict(version="frozen-comparison-v1", arm=arm, bundle=bundle, step=step,
                              panel=split, length=length, controller=model["pin"] if model else None,
                              reader=parent["model"], settings=SETTINGS)
                item = pin_config(config, parent, banks, model)
                run = digest(item)
                need(run not in reservations, "Repeated comparison")
                reservations[run] = dict(index=18+SEEDS.index(seed), seed=seed, split=split, arm=arm,
                                         step=step, bundle=bundle, length=length, **budget(tag),
                                         config=digest(config), identity=item)
    cap = sum(x["max_calls"] for x in reservations.values())
    out = dict(version=1, source=freeze["source_digest"], max_calls=cap, requests=reservations,
               incomplete=sorted(expected-set(runs)))
    if final:
        ids = sorted(r["config"] for r in reservations.values())
        need(len(set(ids)) == 3*len(tags), "Missing locked confirmation comparisons")
        out["confirmation"] = dict(sealed=True, no_tuning=True, candidates_frozen=True,
                                   seeds=list(SEEDS), locked_comparisons=ids)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--policies", type=Path, help="Private verified controller summary")
    parser.add_argument("--lock-confirmation", action="store_true",
                        help="Only after freezing all comparisons for a single final assessment")
    args = parser.parse_args()
    path = args.policies
    pin = file_sha256(path) if path else None
    runs = json.loads(path.read_bytes())["runs"] if path else {}
    if path:
        need(file_sha256(path) == pin and not path.is_symlink(), "Controller report changed")
    out = inventory(runs, final=args.lock_confirmation)
    out["policies_sha256"] = pin
    need(args.dest.parent.stat().st_mode & 0o077 == 0, "Private output required")
    stamp = put(args.dest, out)
    print("Allocated no capacity", len(out["requests"]), "maximum calls", out["max_calls"], stamp)


if __name__ == "__main__":
    main()
