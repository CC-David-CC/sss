"""Schedule and accounting for the signed, three-seed Q1 continuation study."""

from sss.records import digest, file_sha256

from .residual_report import read, require

START = 256
LENGTH = 16
END = 304
SEEDS = (4201, 4202, 4203)
PATHS = {
    "ladder": (2, 3, 4),
    "stay": (1, 1, 1),
    "jump": (4, 4, 4),
    "skip2": (3, 3, 4),
    "skip3": (2, 4, 4),
}
RATE = 0.0001375


def bits(arm, number):
    """Precision of a committed round, before any subsequent conversion."""
    require(
        arm in PATHS and type(number) is int and START <= number <= END,
        "Invalid round or arm",
    )
    return 1 if number == START else PATHS[arm][(number - START - 1) // LENGTH]


def plan(seed, arm):
    require(arm in PATHS and seed in SEEDS, "Unknown study")
    return {
        "version": "q1-path-v1",
        "seed": seed,
        "arm": arm,
        "parent_round": START,
        "widths": list(PATHS[arm]),
        "stage_length": LENGTH,
        "sums": "Q4",
        "moments": "BF16",
        "batch": 32,
        "steps": 64,
        "examples": 2048,
        "rate": RATE,
        "uniform": True,
        "warmup": False,
        "selection": "all seeds; no promotion",
        "outcome": "mean fresh whole answers in 289-304",
    }


def changes(old, new):
    a, b = set(old), set(new)
    require(len(a) == len(old) and len(b) == len(new), "Repeated hit")
    return {"retained": len(a & b), "gained": len(b - a), "lost": len(a - b)}


def chain(root, contract, end):
    link = digest([contract, file_sha256(root / "baseline.json")])
    for i in range(START + 1, end + 1):
        path = root / f"r{i:06d}"
        link = digest(
            [
                link,
                file_sha256(path / "training.json"),
                file_sha256(path / "assessment.json"),
            ]
        )
    return link


def check_head(root, config):
    require(read(root / "config.json") == config, "Configuration changed")
    head = read(root / "head.json")
    n = head["round"]
    expected = bits(config["arm"], n)
    require(
        n > START and head["slot"] == f"slot{n % 2}" and head["bits"] == expected,
        "Wrong head",
    )
    p = root / (head["slot"] + ".pt")
    require(
        not p.is_symlink()
        and p.stat().st_size == head["bytes"]
        and file_sha256(p) == head["sha256"]
        and p.with_suffix(".sha256").read_text().split() == [head["sha256"], p.name],
        "Damaged checkpoint",
    )
    return head


def validate_meta(root, head, meta, config):
    n = head["round"]
    require(
        head["digest"] == digest(meta)
        and meta["contract"] == digest(config)
        and meta["round"] == n
        and meta["step"] == 64 * n
        and meta["bits"] == bits(config["arm"], n)
        and meta["chain"] == chain(root, meta["contract"], n),
        "Invalid state or observation history",
    )
