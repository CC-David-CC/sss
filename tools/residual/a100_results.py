"""Rebuild public tables from the pinned, private A100 export. No checkpoint loading."""

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from sss.records import digest
from sss.suites.ascii_school.research_map import ROOT, parse

REVISION = "c5ce0105d1043942800046c12364c62c8b502740"
EXPORT = "6d8632f3b636fb5de82f4ca33d2fb5035d54747b3c0e16f0dcf600ef770fe589"
SEEDS = (4201, 4202, 4203)
DEPTHS = ((1, 1), (2, 1), (2, 2))
MODES = ("random", "orthogonal", "sample", "white", "pca")
ARMS = ("mini-adamw", "full-adamw", "full-muon", "full-lbfgs")


def check(condition, label):
    if not condition:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, rows):
    with path.open("x", newline="", encoding="utf-8") as output:
        w = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def count_panel(panel, key):
    counts = Counter()
    hits = Counter()
    for skill, ok in panel.values():
        check(type(ok) is bool, "Expected a boolean outcome")
        name = skill.removeprefix("ascii.")
        counts[name] += 1
        hits[name] += ok
    check(len(counts) == 21 and set(counts.values()) == {8}, key)
    return hits


def check_scores(a, previous):
    row = a["row"]
    passed = set(a["passed"])
    check(len(passed) == len(a["passed"]) == row["exact"], "Duplicate or missing hit")
    check(
        (len(previous & passed), len(passed - previous), len(previous - passed))
        == (row["retained"], row["gained"], row["lost"]),
        "Frozen transitions",
    )
    scores = a["scores"]
    check(
        len(scores) == 21
        and sum(s["total"] for s in scores.values()) == 675
        and sum(s["passed"] for s in scores.values()) == len(passed),
        "Frozen scores",
    )
    hits = {k: count_panel(a[k], k) for k in ("fresh", "familiar")}
    for k, v in hits.items():
        check(
            sum(v.values()) == row[k]
            and set(v) == {s.removeprefix("ascii.") for s in scores},
            k,
        )
    return passed, hits


def depth_tables(z, jobs):
    rounds, skills, states = [], [], []
    starts, panels, parents = {}, {}, {}
    for seed in SEEDS:
        for t, k in DEPTHS:
            job = f"fresh-depth-{seed}-{t}-{k}"
            check(jobs[job]["status"] == "passed" and jobs[job]["exit_code"] == 0, job)
            root = f"runs/{job}/"
            baseline = json.loads(z.read(root + "baseline.json"))
            spec = baseline["depth_screen"]
            check(
                (
                    spec["physical"],
                    spec["forward"],
                    spec["backward"],
                    spec["precision"],
                    spec.get("scope", "full"),
                )
                == (8, t, k, "fp32", "full"),
                job,
            )
            initial = baseline["initial"]
            check(
                starts.setdefault(seed, initial) == initial and baseline["round"] == 0,
                "Unmatched start",
            )
            previous = set(baseline["passed"])
            tokens = 0
            seconds = 0.0
            key = {"seed": seed, "forward": t, "backward": k}
            for i in (1, 2, 3):
                path = root + f"r{i:06d}/"
                blob = z.read(path + "assessment.json")
                a = json.loads(blob)
                b = json.loads(z.read(path + "training.json"))
                row = a["row"]
                tokens += b["tokens"]
                seconds += b["seconds"]
                check(
                    (
                        row["round"],
                        row["tokens"],
                        row["qualified"],
                        b["steps"],
                        b["examples"],
                    )
                    == (i, tokens, False, 64, 2048)
                    and math.isclose(seconds, row["seconds"]),
                    "Round budget",
                )
                check(
                    digest(a["selection"]) == b["selection"]
                    and len(a["selection"]) == 2048,
                    "Lesson order",
                )
                if i == 1:
                    familiar = set(a["familiar"])
                    check(familiar <= set(a["selection"]), "Familiar panel")
                check(familiar == set(a["familiar"]), "Changed familiar panel")
                identity = (
                    b["selection"],
                    digest(sorted(familiar)),
                    digest(sorted(a["fresh"])),
                )
                check(panels.setdefault(i, identity) == identity, "Mismatched probes")
                previous, hits = check_scores(a, previous)
                rounds.append(
                    dict(
                        **key,
                        round=i,
                        frozen_675=row["exact"],
                        signed_frozen=2 * row["exact"] - 675,
                        fresh_168=row["fresh"],
                        familiar_168=row["familiar"],
                        retained=row["retained"],
                        gained=row["gained"],
                        lost=row["lost"],
                        protected_lost=row["protected_lost"],
                        train_nll=row["train_loss"],
                        frozen_nll=row["validation_loss"],
                        fresh_nll=row["fresh_loss"],
                        familiar_nll=row["familiar_loss"],
                        tokens=b["tokens"],
                        labels=b["labels"],
                        seconds=b["seconds"],
                        cumulative_tokens=tokens,
                        cumulative_training_s=seconds,
                        training_tps=row["training_tps"],
                        decode_tps=row["decode_tps"],
                        training_peak_bytes=row["training_peak"],
                        evaluation_peak_bytes=row["evaluation_peak"],
                        qualified=row["qualified"],
                        selection_sha256=identity[0],
                        familiar_panel_sha256=identity[1],
                        fresh_panel_sha256=identity[2],
                        candidate_sha256=b["candidate_sha256"],
                        assessment_sha256=sha(blob),
                    )
                )
                for name, s in sorted(a["scores"].items()):
                    skill = name.removeprefix("ascii.")
                    skills.append(
                        dict(
                            **key,
                            round=i,
                            skill=skill,
                            frozen_hits=s["passed"],
                            frozen_items=s["total"],
                            protected_regressions=s["regressions"],
                            familiar_8=hits["familiar"][skill],
                            fresh_8=hits["fresh"][skill],
                        )
                    )
            head = json.loads(z.read(root + "head.json"))
            check(head["slot"] == "slot1", "Final slot")
            slots = [
                z.read(root + f"slot{x}.sha256").decode().split()[0] for x in (0, 1)
            ]
            states.append(
                dict(
                    **key,
                    initial=initial,
                    contract=baseline["contract"],
                    metadata_digest=head["digest"],
                    round2_sha256=slots[0],
                    round3_sha256=slots[1],
                )
            )
            if t == 1:
                parents[seed] = (slots[1], head["digest"], b["candidate_sha256"])
    return {"depth": rounds, "skills": skills, "checkpoints": states}, parents


def catalog_tables(z):
    audit = json.loads(z.read("sss-catalog/audit/catalog-execution.json"))
    planned = {c["id"]: c for c in audit["categories"]}
    register = parse((ROOT / "RESEARCH.md").read_text())
    check(
        len(planned) == 59
        and set(planned) == {r["id"] for r in register if r["evidence"] == "Planned"},
        "Wrong research map",
    )
    status = json.loads(z.read("sss-catalog/status.json"))
    jobs = {j["name"]: j for j in status["jobs"]}
    check(len(jobs) == len(status["jobs"]) == 283, "Missing or duplicate attempt")
    attempts, coverage, results = [], [], {}
    for job, j in sorted(jobs.items()):
        path = f"sss-catalog/results/{job}/"
        check(
            json.loads(z.read(path + "job.json")) == j
            and set(j["categories"]) <= planned.keys(),
            job,
        )
        success = j["status"] == "completed"
        check(
            j["status"] in ("completed", "failed") and (j["exit_code"] == 0) == success,
            job,
        )
        check(success == (path + "result.json" in z.namelist()), job)
        checksum = None
        if success:
            data = z.read(path + "result.json")
            checksum = sha(data)
            result = json.loads(data)
            check(result["categories"] == j["categories"], job)
            results[job] = result
        attempts.append(
            {
                "job": job,
                "backend": j["backend"],
                "categories": " ".join(map(str, j["categories"])),
                "status": j["status"],
                "exit_code": j["exit_code"],
                "result_sha256": checksum,
            }
        )
    for r in register:
        i = r["id"]
        item = {
            "id": i,
            "section": r["section"],
            "category": r["category"],
            "previous_evidence": r["evidence"],
        }
        if i not in planned:
            coverage.append(
                dict(
                    **item, catalog="outside snapshot", cpu=None, gpu=None, failed=None
                )
            )
            continue
        c = planned[i]
        completed = {
            job for job, j in jobs.items() if i in j["categories"] and job in results
        }
        failed = {
            job
            for job, j in jobs.items()
            if i in j["categories"] and job not in results
        }
        check(
            c["name"] == r["category"]
            and failed == set(c["failed_attempts"])
            and not c["pending"],
            i,
        )
        check(
            completed
            and completed == {e["job"] for e in c["receipts"]}
            and len(completed) == c["completed_receipts"] == len(c["receipts"]),
            i,
        )
        counts = Counter(jobs[job]["backend"] for job in completed)
        for e in c["receipts"]:
            path = "results/" + e["job"] + "/result.json"
            check(
                path == e["path"]
                and e["sha256"] == sha(z.read("sss-catalog/" + path))
                and e["backend"] == jobs[e["job"]]["backend"],
                i,
            )
        check(
            (counts["cpu"], counts["gpu"]) == (c["cpu_receipts"], c["gpu_receipts"]), i
        )
        coverage.append(
            dict(
                **item,
                catalog="execution verified",
                cpu=counts["cpu"],
                gpu=counts["gpu"],
                failed=len(failed),
            )
        )
    check(
        len(results) == 209 and not audit["summary"]["invalid_receipts"],
        "Unmatched catalog",
    )
    return {"attempts": attempts, "coverage": coverage}, results


def practice_overlap(data, seed, selection, parent_ids):
    """Reconstruct only the optimizer pilot's split. No validation or blind file needed."""
    import gzip
    import random
    from collections import defaultdict

    groups = defaultdict(list)
    lesson = {}
    for line in gzip.decompress(data).splitlines():
        row = json.loads(line)
        groups[row["skill"]].append(row["id"])
        lesson[row["id"]] = digest({"skill_id": "ascii." + row["skill"], "row": row})
    rng = random.Random(seed + 42000)
    for items in groups.values():
        rng.shuffle(items)
    keys = sorted(groups)
    probe = [groups[key][0] for key in keys]
    train = [groups[keys[i % 21]][1 + i // 21] for i in range(2048)]
    rng.shuffle(train)
    check(
        len(probe) == 21
        and len(set(train)) == 2048
        and not set(probe).intersection(train),
        "Pilot overlap",
    )
    check(sha("\n".join(train).encode()) == selection, "Pilot selection")
    check(parent_ids <= set(lesson.values()), "Unknown parent lesson")
    return tuple(
        sum(lesson[row] in parent_ids for row in rows) for rows in (probe, train)
    )


def followups(z, results, parents, practice):
    optim, geometry, circuits = [], [], []
    for seed in SEEDS:
        base = results[f"full-round-{seed}-mini-adamw"]
        parent_ids = set()
        for i in range(1, 4):
            parent_ids.update(
                json.loads(
                    z.read(f"runs/fresh-depth-{seed}-1-1/r{i:06d}/assessment.json")
                )["selection"]
            )
        seen, replay = practice_overlap(
            practice, seed, base["selection_sha256"], parent_ids
        )
        for arm in ARMS:
            r = results[f"full-round-{seed}-{arm}"]
            p = r["parent"]
            check(
                (p["checkpoint_sha256"], p["metadata_digest"], p["candidate_sha256"])
                == parents[seed],
                "Parent",
            )
            check(
                r["bank_sha256"] == base["bank_sha256"]
                and r["selection_sha256"] == base["selection_sha256"]
                and r["full_trainable_parameters"] == 30482944
                and r["distinct_selected_lessons"] == 2048,
                arm,
            )
            m = r["measurements"]
            before, after = m["baseline"], m["heldout"]
            check(
                before == base["measurements"]["baseline"]
                and before["items"] == after["items"] == 21
                and before["tokens"] == after["tokens"]
                and m["arm"] == arm,
                arm,
            )
            optim.append(
                {
                    "seed": seed,
                    "arm": arm,
                    "parent_sha256": p["checkpoint_sha256"],
                    "selection_sha256": r["selection_sha256"],
                    "probe_seen_by_parent": seen,
                    "selected_seen_by_parent": replay,
                    "before_nll": before["nll"],
                    "after_nll": after["nll"],
                    "before_exact_21": before["exact"],
                    "after_exact_21": after["exact"],
                    "probe_tokens": before["tokens"],
                    "examples": m["examples_including_replays"],
                    "steps_or_closures": m["optimizer_steps_or_closures"],
                    "labels_per_pass": m["total_supervised_tokens"],
                    "seconds": m["seconds"],
                    "peak_bytes": m["peak_cuda_bytes"],
                }
            )
        geo = results[f"geometry-cuda-{seed}-microbatch"]
        check(
            geo["parameter_count"] == 30482944
            and geo["bank_sha256"] == base["bank_sha256"],
            "Geometry bank",
        )
        check(
            sorted(m["mode"] for m in geo["measurements"]) == sorted(MODES),
            "Geometry modes",
        )
        for m in geo["measurements"]:
            check(
                [s["step"] for s in m["steps"]] == list(range(1, 9)), "Geometry steps"
            )
            for s in m["steps"]:
                probe = m["new_verified_examples"] if s["step"] == 8 else {}
                geometry.append(
                    {
                        "seed": seed,
                        "mode": m["mode"],
                        "step": s["step"],
                        "training_s": s["training_seconds"],
                        "init_s": m["initialization_seconds"],
                        "train_nll": s["train_nll"],
                        "grad_norm": s["grad_norm"],
                        "held_nll": s["held"]["nll"],
                        "held_hits": s["held"]["exact"],
                        "held_items": s["held"]["items"],
                        "transfer_nll": probe.get("nll"),
                        "transfer_hits": probe.get("exact"),
                        "transfer_items": probe.get("items"),
                    }
                )
        for m in results[f"weight-synthesis-{seed}"]["measurements"]:
            circuits.append(
                dict(
                    seed=seed,
                    **{
                        key: m[key]
                        for key in (
                            "arm",
                            "circuit_parameters",
                            "circuit_bytes",
                            "integrated_internal_feature_matches",
                            "integrated_inputs",
                            "basic_held_correct",
                            "basic_held_count",
                            "longer_composition_correct",
                            "longer_composition_count",
                        )
                    },
                )
            )
    raw = z.read("sss-catalog/geometry-cpu-parallel/steps.csv").decode()
    cpu = list(csv.DictReader(io.StringIO(raw)))
    check(
        len(cpu) == 120
        and {(int(r["seed"]), r["mode"], int(r["step"])) for r in cpu}
        == {(r["seed"], r["mode"], r["step"]) for r in geometry},
        "CPU replication",
    )
    return {
        "optimizers": optim,
        "geometry": geometry,
        "geometry-cpu": cpu,
        "circuits": circuits,
    }


def matched_probes(results, attempts, parents):
    """Allow-list whole-panel scores. Never traverse examples or predictions."""
    rows = []
    for attempt in attempts:
        job = attempt["job"]
        r = results.get(job, {})
        m = r.get("measurements", {})
        parent = r.get("parent") or (m.get("parent") if isinstance(m, dict) else None)
        attempt["parent_sha256"] = None
        if not parent:
            continue
        seed = r["seed"]
        check(
            parent["parameters"] == 30482944
            and (
                parent["checkpoint_sha256"],
                parent["metadata_digest"],
                parent["candidate_sha256"],
            )
            == parents[seed],
            job,
        )
        attempt["parent_sha256"] = parent["checkpoint_sha256"]
        if not isinstance(m, dict) or job.startswith("full-round-"):
            continue

        def score(label, v, setting, job=job, seed=seed):
            if not isinstance(v, dict) or "items" not in v:
                return
            hits = v.get("exact", v.get("correct"))
            if hits is None:
                return
            check(type(hits) is int and 0 <= hits <= v["items"], job)
            rows.append(
                {
                    "job": job,
                    "seed": seed,
                    **setting,
                    "panel": label,
                    "hits": hits,
                    "items": v["items"],
                    "nll": v.get("nll"),
                    "token_correct": v.get("token_correct"),
                    "tokens": v.get("tokens"),
                    "route_correct": v.get("route_correct"),
                }
            )

        for i, a in enumerate([m, *m.get("measurements", [])]):
            if not isinstance(a, dict):
                continue
            setting = {
                "entry": i,
                "arm": a.get("arm", a.get("mode")),
                "branch": a.get("branch"),
                "rank": a.get("rank"),
                "bit": a.get("bit"),
            }
            for key in (
                "baseline",
                "endpoint",
                "q4",
                "single_heldout",
                "selected_heldout",
                "heldout",
                "heldout_longer_composition",
            ):
                score(key, a.get(key), setting)
            for skill in ("math", "equal", "lookup"):
                if isinstance(a.get("heldout"), dict):
                    score("heldout." + skill, a["heldout"].get(skill), setting)
                for view in ("2", "4", "8"):
                    score(
                        "Q" + view + "." + skill,
                        a.get("heldout_by_view_and_skill", {}).get(view, {}).get(skill),
                        setting,
                    )
                for j, phase in enumerate(a.get("phases", []), 1):
                    score(
                        f"phase{j}.{phase.get('skill', '')}.{skill}",
                        phase.get(skill),
                        setting,
                    )
    check(sum(bool(a["parent_sha256"]) for a in attempts) == 121, "Missing parent")
    return rows


def export(snapshot, practice, target):
    check(sha(snapshot.read_bytes()) == EXPORT, "Different archive export")
    data = practice.read_bytes()
    check(
        sha(data) == "4f84e1f6d2641f59159a872146e085b5a445df2551e0472afce825bc67fc7944",
        "Different practice bank",
    )
    with ZipFile(snapshot) as z:
        check(
            z.testzip() is None and len(z.namelist()) == len(set(z.namelist())),
            "Damaged export",
        )
        status = json.loads(z.read("status.json"))
        check(status["source_revision"] == REVISION, "Different SSS revision")
        jobs = {j["name"]: j for j in status["jobs"]}
        tables, parents = depth_tables(z, jobs)
        catalog, results = catalog_tables(z)
        tables.update(catalog)
        tables["probes"] = matched_probes(results, tables["attempts"], parents)
        tables.update(followups(z, results, parents, data))
        tables["queue"] = []
        for name, j in jobs.items():
            short = {
                "fresh-geometry-pilot": "fresh-geometry",
                "protection-cpu": "protection",
                "recurrent-cpu": "recurrent",
            }.get(name, name)
            retry = f"cpu-retry-logs/{short}.status"
            tables["queue"].append(
                {
                    "job": name,
                    "initial": j["status"],
                    "retry_at_export": z.read(retry).decode().strip()
                    if retry in z.namelist()
                    else None,
                }
            )
        summary = json.loads(z.read("sss-catalog/audit/catalog-execution.json"))[
            "summary"
        ]
        tables["trajectories"] = summary["trajectory_comparison"]
        tables["calibration"] = summary["committor_calibration"]["leave_one_parent_out"]
        tables["sharing"] = summary["actual_llm_pair"]
        tables["packed"] = []
        for device in ("cpu", "gpu"):
            rec = json.loads(z.read(f"logs/packed-107-114-{device}.out"))
            tables["packed"].append(
                dict(
                    backend=device,
                    exhaustive=rec["exhaustive_inputs"],
                    permuted=rec["permuted_inputs"],
                    corruptions_detected=rec["detected_gate_and_layout_corruptions"],
                    **{
                        k + "_s": v
                        for k, v in rec["mean_seconds_including_pack_unpack"].items()
                    },
                )
            )
    target.mkdir(parents=True, exist_ok=False)
    for name, rows in tables.items():
        write(target / (name + ".csv"), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("practice", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    export(args.snapshot, args.practice, args.target)
