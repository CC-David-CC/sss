"""Measure single-round zeroes and first supervised errors without executing tools."""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from sss.suites.ascii_school.chat import CONTROLS, spans
from sss.suites.ascii_school.residual_report import read, require
from tools.residual.stage_pairs import SEEDS


def drops(rows, end):
    series = defaultdict(dict)
    for r in rows:
        d = series[int(r["seed"]), r["skill"]]
        n = int(r["round"])
        require(
            n not in d and int(r["fresh_cases"]) == 8, "Duplicate or invalid budget"
        )
        d[n] = (int(r["correct"]), int(r["fresh_correct"]), int(r["cases"]))
    from sss.suites.ascii_school import SKILLS

    require(set(series) == {(s, k) for s in SEEDS for k in SKILLS}, "Missing skill")
    for (seed, skill), d in sorted(series.items()):
        require(set(d) == set(range(1, end + 1)), "Incomplete history")
        for n in range(2, end):
            a, b, c = d[n - 1], d[n], d[n + 1]
            require(a[2] == b[2] == c[2] > 0, "Changed denominator")
            if b[:2] == (0, 0) and min(a[0], c[0]) * 4 >= 3 * b[2]:
                yield {
                    "seed": seed,
                    "skill": skill,
                    "round": n,
                    "before": a[0],
                    "after": c[0],
                    "cases": b[2],
                    "fresh_before": a[1],
                    "fresh_after": c[1],
                }


def first(pair, pred):
    ids, mask = pair
    for i, (start, target) in enumerate(spans(ids, mask)):
        for j, t in enumerate(target):
            p = pred[start - 1 + j]
            if p != t:
                return f"{i + 1}/{j + 1}/{CONTROLS.get(t, str(t))}/{CONTROLS.get(p, str(p))}"
    return "exact"


def diagnose(bank, root, doc, end):
    pins = read(doc / "sources.json")
    require([p["seed"] for p in pins] == list(SEEDS), "Missing seeds")
    for p in pins:
        path = root / f"dense-{p['seed']}-{end}-v1" / "slot0.pt"
        yield from replay(bank, path, p, end)


def replay(bank, path, p, end):
    import torch

    from sss.suites.ascii_school.attention import validation
    from sss_integration.ascii_head_screen import PIN
    from tools.residual.needle_move import (
        file_sha256,
        identity,
        load_checkpoint,
        materialize,
        new_model,
    )
    from tools.residual.schema_key import envelope, exact, opening

    torch.set_num_threads(1)
    require(file_sha256(bank / "manifest.json") == PIN, "Wrong bank")
    panel = validation(bank)
    seed = p["seed"]
    require(file_sha256(path) == p["checkpoint"], "Wrong checkpoint")
    net = new_model(seed).eval().requires_grad_(False)
    net.eval_dtype = torch.float32
    net.load_state_dict(load_checkpoint(path)["weights"])
    require(identity(net) == p["candidate"], "Wrong candidate")
    for skill in ("weather", "tool_pair", "tool_box"):
        cases = [v for k, v in panel.values() if k == skill]
        require(len(cases) == 32, "Bad coverage")
        counts = Counter()
        errors = Counter()
        constrained = Counter()
        fixed = Counter()
        complete = Counter()
        with torch.no_grad():
            for j in range(0, len(cases), 8):
                batch = cases[j : j + 8]
                x, y = materialize(batch, "cpu")
                logits = net(x)
                require(torch.isfinite(logits).all(), "Invalid logits")
                pred = logits.argmax(-1)
                results = [
                    first(pair, z) for pair, z in zip(batch, pred.tolist(), strict=True)
                ]
                require(
                    [r == "exact" for r in results]
                    == ((pred == y) | (y == -100)).all(1).tolist(),
                    "Score mismatch",
                )
                counts.update(results)
                constrained.update(
                    exact(pair, z) for pair, z in zip(batch, pred.tolist(), strict=True)
                )
                fixed.update(
                    exact(pair, z, opening)
                    for pair, z in zip(batch, pred.tolist(), strict=True)
                )
                complete.update(
                    exact(pair, z, envelope)
                    for pair, z in zip(batch, pred.tolist(), strict=True)
                )
                errors.update(((pred != y) & (y != -100)).sum(1).tolist())
        yield {
            "seed": seed,
            "end": end,
            "skill": skill,
            "outcomes": counts,
            "wrong_tokens_per_item": errors,
            "schema_key": constrained,
            "opening": fixed,
            "envelope": complete,
        }


if __name__ == "__main__":
    bank, root, doc, end = sys.argv[1:]
    with (Path(doc) / "skills.csv").open() as f:
        events = list(drops(csv.DictReader(f), int(end)))
    print(
        json.dumps(
            {
                "events": events,
                "replay": list(diagnose(Path(bank), Path(root), Path(doc), int(end))),
            },
            indent=2,
        )
    )
