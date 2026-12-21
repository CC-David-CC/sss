"""Descriptive outcome PCA over matched scratch runs. Offline optional NumPy."""

import json
import sys
from pathlib import Path

import numpy as np

from sss.records import file_sha256
from sss.suites.ascii_school.residual_report import read, require
from sss.suites.ascii_school.scratch_windows import LOW, Q3, Q4, SEEDS, SKILLS, review


def axes(x):
    x = np.asarray(x, dtype=float)
    require(x.ndim == 2 and np.isfinite(x).all(), "Incomplete measurements")
    centered = x - x.mean(axis=0)
    _u, s, v = np.linalg.svd(centered, full_matrices=False)
    require(s[0] > 0, "No variation")
    for row in v:
        if row[np.argmax(abs(row))] < 0:
            row *= -1
    scores = centered @ v.T
    require(np.allclose(scores @ v, centered), "Invalid reconstruction")
    return s**2 / (s @ s), v, scores


def build(root):
    data = {}
    matched = {}
    for name, modes in [("low256", LOW), ("q3-256", Q3), ("q4-start256", Q4)]:
        src = root / name
        for path, h in read(src / "manifest.json").items():
            require(file_sha256(src / path) == h, "Changed record")
        for r in read(src / "proofs.json")["runs"]:
            pair = r["initial"], r["schedule"]
            require(matched.setdefault(r["seed"], pair) == pair, "Unmatched training")
        for mode, doc in review(src, modes).items():
            require(data.setdefault(mode, doc) == doc, "Control changed")
    skills = sorted(SKILLS)
    modes = list(data)

    def rates(mode, seed):
        rows = [r for r in data[mode]["rows"] if r["end"] == 256 and r["seed"] == seed]
        (row,) = rows
        return [100 * row["skills"][k][1] / 256 for k in skills]

    x = np.array([[rates(m, s) for s in SEEDS] for m in modes])
    require(
        x.shape == (11, 3, 21) and x.min() >= 0 and x.max() <= 100, "Invalid coverage"
    )
    out = {
        "skills": skills,
        "methods": modes,
        "seeds": SEEDS,
        "fresh_percent": x.tolist(),
    }
    for label, inds in [
        ("all", list(range(len(modes)))),
        (
            "without_q2_q3",
            [i for i, m in enumerate(modes) if not m.startswith(("q2-", "q3-"))],
        ),
    ]:
        z = x[inds]
        var, v, scores = axes(z.mean(axis=1))
        out[label] = {
            "indices": inds,
            "variance": var.tolist(),
            "axes": v[:2].tolist(),
            "scores": scores[:, :2].tolist(),
            "leave_seed_out_cosine": [
                float(abs(axes(np.delete(z, i, axis=1).mean(axis=1))[1][0] @ v[0]))
                for i in range(3)
            ],
        }
        print(label, var[:2], out[label]["leave_seed_out_cosine"])
        for a in v[:2]:
            print([(skills[i], round(float(a[i]), 3)) for i in np.argsort(-abs(a))[:5]])
    print(
        "best across methods",
        sorted(
            zip(skills, x.mean(axis=1).max(axis=0).round(2).tolist()),
            key=lambda r: r[1],
        )[:7],
    )
    return out


if __name__ == "__main__":
    result = build(Path("docs/benchmarks"))
    with Path(sys.argv[1]).open("x") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
