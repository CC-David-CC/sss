"""Build public learning curves from aggregate three-seed reports."""

import argparse
import csv
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

from .plateau import looks


def points(document):
    obs = document["observations"]
    if (
        len(obs) != 3
        or len(set(document["initial"])) != 3
        or looks(obs) != document["looks"]
    ):
        raise ValueError("Unverified study")
    for i, matched in enumerate(zip(*obs, strict=True), 1):
        if len({r["fresh_panel"] for r in matched}) != 1:
            raise ValueError("Different fresh questions")
        for seed, r in enumerate(matched, 4201):
            if (
                r["round"] != i
                or r["exact"] != sum(r["skills"].values())
                or r["fresh"] != sum(r["fresh_skills"].values())
            ):
                raise ValueError("Score mismatch")
            row = dict(
                seed=seed,
                round=i,
                validation=100 * r["exact"] / 675,
                fresh_pct=100 * r["fresh"] / 168,
                memory_gib=r["peak"] / 2**30,
            )
            for key in (
                "tokens",
                "seconds",
                "exact",
                "fresh",
                "retained",
                "lost",
                "gained",
                "protected_lost",
                "training_tps",
                "decode_tps",
                "validation_loss",
                "fresh_loss",
                "train_loss",
            ):
                row[key] = r[key]
            if not all(math.isfinite(x) and x >= 0 for x in row.values()):
                raise ValueError("Invalid measurement")
            if "familiar" in r:
                if (
                    r["familiar"] != sum(r["familiar_skills"].values())
                    or not math.isfinite(r["familiar_loss"])
                    or r["familiar_loss"] < 0
                ):
                    raise ValueError("Invalid practice score")
                row.update(
                    familiar=r["familiar"],
                    familiar_loss=r["familiar_loss"],
                    familiar_pct=100 * r["familiar"] / 168,
                )
            else:
                row.update(familiar="", familiar_loss="", familiar_pct="")
            yield row


def svg(rows):
    colors = ["#00699a", "#ae431c", "#007454"]
    data = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 890" font-family="sans-serif" fill="#183149">',
        '<rect width="1060" height="890" fill="#f9fafc"/>',
        '<text x="44" y="43" font-size="25" font-weight="bold">ASCII School · exact answers across three initializations</text>',
    ]
    for j, color in enumerate(colors):
        data.append(
            f'<text x="{45 + j * 150}" y="76" fill="{color}" font-weight="bold">Seed {4201 + j}</text>'
        )
    panels = [
        (
            "tokens",
            "validation",
            "Frozen validation (%)",
            "Million transcript tokens",
            1e6,
        ),
        (
            "tokens",
            "fresh_pct",
            "Fresh questions (%)",
            "Million transcript tokens",
            1e6,
        ),
        ("seconds", "validation", "Frozen validation (%)", "Update seconds", 1),
        (
            "decode_tps",
            "validation",
            "Frozen validation (%)",
            "Greedy tokens/s · uncached",
            1,
        ),
        (
            "tokens",
            "validation_loss",
            "Validation loss",
            "Million transcript tokens",
            1e6,
        ),
        (
            "tokens",
            "lost",
            "Answers lost since prior round",
            "Million transcript tokens",
            1e6,
        ),
    ]
    for i, (x, y, title, label, scale) in enumerate(panels):
        left = 82 + i % 2 * 513
        bottom = 288 + 256 * (i // 2)
        xmax = max(r[x] / scale for r in rows) * 1.03 or 1
        ymax = math.ceil(max(r[y] for r in rows) * 1.03) or 1
        data.append(
            f'<text x="{left}" y="{bottom - 172}" font-weight="bold">{escape(title)}</text>'
        )
        for tick in range(5):
            v = tick / 4
            yy = bottom - 150 * v
            xx = left + 400 * v
            data.append(
                f'<path d="M{left} {yy}h400" stroke="#dbe3ea"/><text x="{left - 10}" y="{yy + 4}" font-size="12" text-anchor="end">{ymax * v:.2g}</text>'
            )
            data.append(
                f'<text x="{xx}" y="{bottom + 18}" font-size="12" text-anchor="middle">{xmax * v:.3g}</text>'
            )
        data.append(
            f'<text x="{left + 200}" y="{bottom + 40}" text-anchor="middle" font-size="14">{escape(label)}</text>'
        )
        for j, color in enumerate(colors):
            coords = [
                (left + 400 * r[x] / scale / xmax, bottom - 150 * r[y] / ymax)
                for r in rows
                if r["seed"] == 4201 + j
            ]
            if x == "decode_tps":
                data.extend(
                    f'<circle cx="{a:.1f}" cy="{b:.1f}" r="2.4" opacity=".7" fill="{color}"/>'
                    for a, b in coords
                )
            else:
                path = " ".join(f"{a:.1f},{b:.1f}" for a, b in coords)
                data.append(
                    f'<polyline points="{path}" stroke="{color}" stroke-width="1.8" fill="none"/>'
                )
    data.append(
        '<text x="44" y="873" font-size="13">675 frozen questions and 168 fresh probes per round. Each point is one checkpoint. Blind evaluation remains sealed.</text></svg>'
    )
    return "\n".join(data)


def export(document, folder):
    rows = list(points(document))
    folder.mkdir(parents=True, exist_ok=False)
    with (folder / "rounds.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with (folder / "skills.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "seed",
                "round",
                "skill",
                "correct",
                "cases",
                "fresh_correct",
                "fresh_cases",
                "practice_correct",
                "practice_cases",
            ]
        )
        for seed, series in enumerate(document["observations"], 4201):
            for row in series:
                for name, count in sorted(row["fresh_skills"].items()):
                    writer.writerow(
                        [
                            seed,
                            row["round"],
                            name,
                            row["skills"]["ascii." + name],
                            35 if name == "needle" else 32,
                            count,
                            8,
                            row.get("familiar_skills", {}).get(name, ""),
                            8 if "familiar" in row else "",
                        ]
                    )
    (folder / "curves.svg").write_text(svg(rows))
    (folder / "decisions.json").write_text(
        json.dumps(document["looks"], indent=2) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("study", type=Path)
    parser.add_argument("directory", type=Path)
    options = parser.parse_args()
    export(json.loads(options.study.read_bytes()), options.directory)
