"""Validate the human-readable SSS study register for offline use."""

from collections import Counter
import hashlib
import json
from pathlib import Path

SECTIONS = ("Matter", "Geometry", "Dynamics", "Knowledge", "Agency")
EVIDENCE = ("Planned", "CPU", "Archive", "P4", "RTX")
FIELDS = (
    "id",
    "section",
    "category",
    "hypothesis",
    "test",
    "check",
    "related",
    "evidence",
)


ROOT = Path(__file__).resolve().parents[3] / "docs/residual"
REGISTRY = "c2977eb3709f8d0dfe4607ceeeed97b7e13911c004cd1e0bdf178294b11294d4"
STUDIES = {
    "attention": "58c1f8e7ec52a950a9c5e40024ce9023cbc2f0ef424d3a982956715e77098b66",
    "digits": "330da5b28ac8dd43d2dc2f0adb9cc053b14b7c26a7705da9394d6bd44bc27b79",
    "lora": "c3ae6f23bd49e803cce7b496e48136e8fe3d8a412b30acb21a6ea3e69690595e",
    "lut": "2d304bf846a5b6448200ac32798b30839ce6cedea651a35dab999084c0f3aa19",
    "residual": "10f3738a60422886b1410d213b0578301a3fe7ded339b289351249b0803460e5",
}


def verified(path, sha):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError("Unrecognized revision 3 input")
    return json.loads(raw)


def definitions(folder=ROOT):
    catalog = verified(folder / "categories.json", REGISTRY)
    if [x["id"] for x in catalog] != list(range(1, 116)) or len(
        {x["family"] for x in catalog}
    ) != 9:
        raise ValueError("Incomplete register")
    studies = {}
    for name, sha in STUDIES.items():
        spec = verified(folder / "studies" / (name + ".json"), sha)
        ids = spec["category_ids"]
        if (
            spec["mode"] != "dry_run"
            or spec["schema"] != "sss.handoff.study.v1"
            or spec["study"] in studies
            or not ids
            or len(set(ids)) != len(ids)
            or any(type(j) is not int or not 1 <= j <= 115 for j in ids)
        ):
            raise ValueError("Invalid or duplicate study")
        studies[spec["study"]] = spec
    return catalog, studies


def parse(source, folder=ROOT):
    catalog, studies = definitions(folder)
    rows = []
    group = None
    for line in source.splitlines():
        if line.startswith("## "):
            group = line[3:]
        if not line.startswith("|") or line.startswith(("| ID ", "| ---")):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not line.endswith("|") or not all(cells) or not group:
            raise ValueError("Incomplete research category")
        row = dict(zip(FIELDS, cells, strict=True))
        row["id"] = int(row["id"])
        row["origin"] = group
        if row["section"] not in SECTIONS or row["evidence"] not in EVIDENCE:
            raise ValueError("Unknown section or evidence class")
        if row["id"] != len(rows) + 1 or len(rows) >= len(catalog):
            raise ValueError("Unexpected category order")
        spec = catalog[len(rows)]
        if row["category"] != spec["category"]:
            raise ValueError("Category name differs from revision 3")
        row.update(spec)
        row["studies"] = ", ".join(
            k for k, v in studies.items() if row["id"] in v["category_ids"]
        )
        rows.append(row)
    if [r["id"] for r in rows] != list(range(1, 116)):
        raise ValueError("Expected one ordered entry per research category")
    names = Counter(r["category"].casefold() for r in rows)
    if max(names.values()) != 1 or {r["section"] for r in rows} != set(SECTIONS):
        raise ValueError("Duplicate name or missing section")
    for r in rows:
        links = [int(i) for i in r["related"].split(",")]
        if (
            r["id"] in links
            or len(set(links)) != len(links)
            or not set(links) <= {entry["id"] for entry in rows}
        ):
            raise ValueError("Invalid link between research categories")
    return rows
