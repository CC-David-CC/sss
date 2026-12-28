"""Check all fifteen 7614 on-device comparisons against the frozen offline reference."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import key, regular, sha, stable


ROOT = Path(__file__).resolve().parents[3]/"docs/residual/learned-composition"
DEST = ROOT/"E2-POSITION-REPLAY"
PROTOCOL = "ceffd5ba52ada5519b4cf769833edf7c76366a61caa1f9cdb8dcf9cddd7f0ce9"
OFFLINE = "b44b2d40e9f412513db1061846e2aeb34cf5b6a5d663eaf8ae51b1a030de9cdf"
POLICIES = "b79196dc89ddde232d53fc33eb0214d0e4137740372b14c52f460d9d3da17d75"
PARENT = "31d286fcca479e412b1b71853c95e19e6a0ce98a1e779cfef4ebdac6565076e8"
BANK = "349708c3ab4d1fcd1769b275881e589f083c0a1b514f371488c12cec5b3a3c7a"
STEPS = (9216, 12288)
BUNDLES = {
    "reference": (("native", "both"), ("supplied", 0)),
    "partial": (("first", "second"), ("reverse", 9216)),
    "contrast": (("equal", "both_shift"), ("reverse", 12288)),
}


def schedule(bundle):
    kinds, extra = BUNDLES[bundle]
    return [[k, t] for k in kinds for t in STEPS]+[list(extra)]


def marker(bundle, tape, models):
    need(sha(tape) and set(models) == set(map(str, STEPS)) and all(sha(v) for v in models.values()),
         "Invalid tape or models")
    config = dict(version="E2-position-live-v1", plan=PROTOCOL, offline=OFFLINE, models=models,
                  reader=None, bundle=bundle, tape=tape, panel="validation", schedule=schedule(bundle))
    return config


def binding(cfg):
    return key("position-live", digest(cfg), PARENT, "binary", 30451712, 7614, digest(cfg["schedule"]), BANK)


def seconds(value):
    need(type(value) in (int, float) and isfinite(value) and value >= 0, "Invalid elapsed seconds")
    return value


def measure(cost, online, calls):
    need(cost["method"] == ("online" if online else "offline_join")
         and cost["calls"] == calls and type(cost["calls"]) is int, "Unmatched cost method or count")
    t, wall = map(seconds, (cost["execution_s"], cost["elapsed_s"]))
    need(t <= wall, "Impossible timings")
    return dict(execution_s=t, elapsed_s=wall)


def clean_pair(row, task, baseline, reference):
    mode, step = task
    need([row["setting"], row["step"]] == task, "Task order changed")
    cell = baseline["checkpoints"][str(step)][mode] if step else baseline["supplied"]
    calls = row["calls"]
    need(type(calls) is int and 0 <= calls <= 27648 and calls == row["lookups"] == cell["lookups"],
         "Inconsistent rewound reads")
    need(cell["requests"] == 13824 and row["scores"] == cell["orders"], "Changed frozen comparison")
    need(all(sha(row[f]) for f in ("ids", "decisions", "groups")) and row["ids"] == reference["ids"],
         "Wrong question order or missing proof")
    if mode == "native":
        need(row["decisions"] == reference["decisions"], "Native path changed")
    return dict(setting=mode, step=step, calls=calls, decisions=row["decisions"], groups=row["groups"],
                differences=cell.get("differences", 0), orders=cell["orders"],
                online=measure(row["online"], True, calls), cached=measure(row["cached"], False, calls))


def private(folder, offline, native):
    """Read only a completed immutable attempt. Emit an allowlist of proof fields."""
    need(folder.resolve() == folder and sha(folder.name), "Invalid run directory")
    receipt = folder/"complete.json"
    need(0 < regular(receipt)[2] < 16384, "Missing receipt")
    stamp = sha256(receipt.read_bytes()).hexdigest()
    meta = json.loads(stable(receipt, stamp))
    need(meta["status"] == "COMPLETE" and meta["step"] == 49152 and meta["save"] == PARENT
         and meta["summary"]["file"] == "private.json", "Incomplete attempt")
    path = folder/"private.json"
    need(0 < regular(path)[2] < 1048576, "Wrong evidence size")
    pin = meta["summary"]["sha256"]
    source = json.loads(stable(path, pin))
    kind = source["config"]["bundle"]
    proof = source["census"]
    want = marker(kind, proof["pin"], offline["policies"])
    want["reader"] = offline["reader"]
    identity = binding(want)
    need(meta["identity"] == identity and meta["run_id"] == folder.name == digest(identity)
         and source["config"] == want and source["reader"] == want["reader"]
         and sha(source["source"]) and source["source"] == meta["code"], "Receipt binding changed")
    need(proof["calls"] == 4608 and len(source["pairs"]) == 5, "Missing device census or a condition")
    results = [clean_pair(row, task, offline["panels"]["validation"], native[str(task[1] or STEPS[0])])
               for row, task in zip(source["pairs"], want["schedule"], strict=True)]
    replay = sum(r["calls"] for r in results)
    need(source["lookups"] == replay and source["calls"] == replay+4608, "Unexpected calls")
    return dict(bundle=kind, attempts=pin, identity=folder.name, code=meta["code"], tape=proof["pin"],
                census_s=seconds(proof["elapsed_s"]), setup_s=seconds(source["setup_s"]),
                evaluation_s=seconds(source["evaluation_s"]), allocated_B=source["peak_B"],
                reserved_B=source["reserved_B"], pairs=results)


def validate(reports, offline, native):
    need(len(reports) == 3 and {r["bundle"] for r in reports} == set(BUNDLES), "Incomplete comparison")
    need(len({r["tape"] for r in reports}) == len({r["code"] for r in reports}) == 1,
         "Different primitive census or code")
    need(len({r["attempts"] for r in reports}) == 3 and len({r["identity"] for r in reports}) == 3,
         "Duplicate attempt")
    need(native["9216"]["ids"] == native["12288"]["ids"], "Different native identifiers")
    baseline = offline["panels"]["validation"]
    flat = []
    for r in reports:
        need(set(r) == {"bundle", "attempts", "identity", "code", "tape", "census_s", "setup_s",
                        "evaluation_s", "allocated_B", "reserved_B", "pairs"}, "Unapproved receipt fields")
        need(all(sha(r[x]) for x in ("attempts", "code", "identity")), "Wrong receipt digest")
        want = marker(r["bundle"], r["tape"], offline["policies"])
        want["reader"] = offline["reader"]
        need(r["identity"] == digest(binding(want)), "Different allocation identity")
        need(all(type(r[k]) is int for k in ("allocated_B", "reserved_B")) and
             0 < r["allocated_B"] <= r["reserved_B"], "Invalid memory counts")
        seconds(r["setup_s"])
        time = seconds(r["census_s"])
        for pair, task in zip(r["pairs"], want["schedule"], strict=True):
            need(set(pair) == {"setting", "step", "calls", "decisions", "groups", "differences",
                               "orders", "online", "cached"}, "Unapproved comparison fields")
            mode, step = task
            need([pair["setting"], pair["step"]] == task and sha(pair["groups"]) and sha(pair["decisions"]),
                 "Wrong condition or proof")
            if mode == "native":
                need(pair["decisions"] == native[str(step)]["decisions"], "Different native decisions")
            cell = baseline["checkpoints"][str(step)][mode] if step else baseline["supplied"]
            need(pair["orders"] == cell["orders"] and pair["calls"] == cell["lookups"]
                 and pair["differences"] == cell.get("differences", 0), "Changed reference")
            for k in ("online", "cached"):
                t = pair[k]
                need(set(t) == {"execution_s", "elapsed_s"}
                     and seconds(t["execution_s"]) <= seconds(t["elapsed_s"]), "Unmatched cost")
                time += t["elapsed_s"]
            flat.append(pair)
        need(time <= seconds(r["evaluation_s"])+1e-6, "Timings exceed the measured session")
    ref, = [p for p in flat if p["setting"] == "supplied"]
    for pair in flat:
        same = pair["decisions"] == ref["decisions"]
        need(same == (pair["differences"] == 0) and (not same or pair["groups"] == ref["groups"]),
             "Inconsistent traces or group proof")
    need(sum(row["calls"] for row in flat) == baseline["lookups"], "Incomplete device calls")
    return flat


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", nargs=3, type=Path)
    p.add_argument("--out", type=Path, default=DEST/"online.json")
    args = p.parse_args()
    stable(DEST/"ONLINE-PLAN.md", PROTOCOL)
    offline = json.loads(stable(DEST/"7614.json", OFFLINE))
    native = json.loads(stable(ROOT/"E2-POLICIES/scores.json", POLICIES))["runs"]["7614-binary"]["fingerprints"]
    reference = {s: obj["validation"] for s, obj in native.items() if s in ("9216", "12288")}
    if args.inputs:
        rows = [private(f, offline, reference) for f in args.inputs]
        validate(rows, offline, reference)
        with args.out.open("x") as f:
            print(json.dumps(rows, separators=(",", ":"), allow_nan=False), file=f)
    pairs = validate(json.loads(args.out.read_bytes()), offline, reference)
    print(len(pairs), "matched conditions,", sum(p["calls"] for p in pairs), "paired reads plus 13824 census calls")


if __name__ == "__main__":
    main()
