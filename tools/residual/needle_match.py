"""Verify paired practice before and after training on sealed local study files."""

import json
import sys
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.interventions import contract
from sss.suites.ascii_school.needle_practice import variants
from sss.suites.ascii_school.plateau import read_run
from sss.suites.ascii_school.residual_report import require
from sss_integration.ascii_school_cuda import PROFILES, School, load_checkpoint


def main(bank, root, seed, limit):
    s = int(seed)
    end = int(limit)
    require(s in (4201, 4202, 4203) and end in (768, 769, 784), "Unexpected pair")
    pins = json.loads(
        (Path(__file__).parents[2] / "docs/residual/dense768/sources.json").read_bytes()
    )
    (pin,) = [r for r in pins if r["seed"] == s]
    spec = {
        "profile": "small",
        "shape": PROFILES["small"],
        "codec": "ascii-v2",
        "seed": s,
        "lr": 0.00055,
        "optimizer": "fused-adamw-v1",
        "budget": 2048,
        "examples": 2048,
        "batch": 32,
        "rounds": 32,
    }
    school = School(Path(bank), digest(spec))
    g = school.guard(None, None, round_examples=2048, max_rounds=32)
    lessons, pools = g._materialize({"lesson_ids": []})
    for mode in ("control", "query"):
        d = Path(root) / f"{s}-{mode}"
        head = json.loads((d / "head.json").read_bytes())
        require(head["slot"] == f"slot{end % 2}", "Unexpected slot")
        current = load_checkpoint(d / (head["slot"] + ".pt"))["meta"]
        require(
            current["round"] == end and digest(current) == head["digest"], "Bad head"
        )
        _, rows = read_run(d, end)
        require(
            current["candidate"]["candidate_sha256"] == rows[-1]["candidate"],
            "Different candidate",
        )
        parent = Path(root).parent / "parents" / str(s) / "slot0.pt"
        require(file_sha256(parent) == pin["checkpoint"], "Unverified parent")
        meta = load_checkpoint(parent)["meta"]
        require(
            meta["round"] == 768
            and meta["candidate"]["candidate_sha256"] == rows[767]["candidate"],
            "Wrong parent",
        )

        require(
            contract(
                digest(
                    [
                        g.policy_id,
                        "research-only-v1",
                        meta["initial"],
                        "constant-warm64",
                    ]
                ),
                "needle-" + mode,
            )
            == current["contract"],
            "Matched practice check failed",
        )
        m, e, added = variants(lessons, set(school.tree.cases), "needle-" + mode)

        from types import SimpleNamespace

        from sss.suites.ascii_school.school import verify
        from sss_integration.ascii_research import probe

        excluded = (
            added | set(school.tree.cases) | {v["row"]["id"] for v in lessons.values()}
        )
        order = []
        probes = []
        changed = 0
        for n in range(769, 785):
            ids = g._select(pools, sorted(pools), meta["cursors"], [])
            require(len(ids) == len(set(ids)) == 2048, "Matched practice check failed")
            if n <= end:
                require(
                    rows[n - 1]["selection"] == digest([m.get(i, i) for i in ids]),
                    "Order mismatch",
                )
            order.append(digest(ids))
            changed += sum(i in m for i in ids)
            for i in ids:
                if i not in m:
                    continue
                a, b = verify(lessons[i]["row"])
                x, y = verify(e[m[i]]["row"])
                require(
                    b == y and a[b.index(1) :] == x[y.index(1) :],
                    "Matched practice check failed",
                )
            panel = list(probe(SimpleNamespace(school=school), n, excluded))
            require(len(panel) == 168, "Matched practice check failed")
            if n <= end:
                require(
                    rows[n - 1]["fresh_panel"]
                    == digest(sorted(k for k, _, _ in panel)),
                    "Fresh panel mismatch",
                )
            probes.append(digest([k for k, _, _ in panel]))
        if mode == "control":
            baseline = (order, probes, [r["tokens"] for r in rows[768:]])
        else:
            require(
                baseline == (order, probes, [r["tokens"] for r in rows[768:]]),
                "Matched practice check failed",
            )
        print(mode, changed, digest(order), digest(probes))


if __name__ == "__main__":
    main(*sys.argv[1:])
