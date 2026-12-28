"""The four final readouts of one frozen parent and its own child."""

from hashlib import sha256
import json

from .reader_key_rank import STEPS, readings, require
from .reader_substeps import SEEDS
from .reader_switch_early import ARMS, SPLITS

PLAN = "f2986774e65c877c19d2adb045e2ad3554aea63d9475bcf1074b41929d721195"
SUMMARY = "67d354becffbb13d6ff7d2b4c55ac7db24ccf04873cda94bf84bbbd593194b05"
CELLS = ("PP", "PC", "CC", "CP")


def references(root, seed):
    require(type(seed) is int and seed in SEEDS, "Unknown seed")
    require(sha256((root.parents[1]/"SUBSTEPS-OUTPUT.md").read_bytes()).hexdigest() == PLAN,
            "Changed output plan")
    grid = readings(root)
    raw = (root/"key-rank"/"summary.json").read_bytes()
    require(sha256(raw).hexdigest() == SUMMARY, "Different key comparison")
    records = {(v["step"], v["seed"]): v for v in json.loads(raw)["readers"]}
    sources, frozen = {}, {}
    for label, step in zip("PC", STEPS, strict=True):
        src = grid[step, seed]
        record = records[step, seed]
        require(record["checkpoint"] == src["sha256"] and record["model"] == src["rows"][-1]["model"]
                and record["panels"] == src["design"]["panels"], "Wrong diagonal")
        sources[label], frozen[label] = src, record
    return sources, frozen


def diagonal(scores, expected):
    """Match every shared Self count, including the 16-bin intersection."""
    for split in SPLITS:
        got, ref = scores[split], expected["scores"][split]
        for op in ("A", "B"):
            new, old = (s["operations"][op] for s in (got, ref))
            require(new["self"] == old["self"] and
                    all(new["value"][k] == v for k, v in old["value"].items()), "Changed single call")
        for name, old in ref["programs"].items():
            new = got["programs"][name]
            require(new["joint"] == old["joint"]["self"], "Changed joint histogram")
            for mode in ARMS:
                arm = old["arms"][mode]
                require(new["arms"][mode] == {k: v for k, v in arm.items() if k != "follows_swap"},
                        "Changed diagonal path")


def same_rows(scores, baseline):
    for split in SPLITS:
        for op in ("A", "B"):
            for mode in ("value", "self"):
                require(scores[split]["operations"][op][mode]["row"] ==
                        baseline[split]["operations"][op][mode]["row"], "Different first location")
