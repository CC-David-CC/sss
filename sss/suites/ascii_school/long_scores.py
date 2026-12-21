"""Read verified training aggregates. Never score an absent run as a wrong answer."""

import csv
from pathlib import Path

from sss.records import file_sha256
from sss.signed import performance

from . import SKILLS
from .dense_windows import windows
from .residual_report import HASH, read, require
from .scratch_windows import Q4, SEEDS

DOCS = Path(__file__).resolve().parents[3] / "docs"
MAIN = "adaptive"
LOW = ("q1-sum4", "q2-sum4", "q3-sum4", "q3-sum8", "q3-bf16", "q3-fp32", "q4-sum4")
NAMES = {
    MAIN: "Adaptive practice",
    "bf16": "Uniform BF16",
    "q4-master": "Q4 + FP32 master",
    "q4-direct": "Direct Q4",
    "q4-stream": "Streamed Q4",
    **{
        m: m[:2].upper() + " / " + m[3:].upper().replace("SUM", "Q") + " sums"
        for m in LOW
    },
}
PANELS = {"frozen": 675, "fresh": 168}
FORMATS = ("fp32", "bf16", "sym8", "sym4", "q4_k", "mixed_k")
UPDATES = (
    "constant",
    "double",
    "half",
    "quarter",
    "eighth",
    "sixteenth",
    "fp16-fp32",
    "fp32-fp32",
    "fp32-fp64",
    "q1-bf16",
    "q1-sum4",
    "q2-bf16",
    "q2-sum4",
    "q2-sum8",
    "q4-master",
    "q4-direct",
    "q4-grad",
    "q4-moments",
    "q4-both",
    "q4-recompute",
    "q4-serial",
    "q4-stream",
    "q4-sum4",
    "q4-sum8",
    "step-high-first",
    "step-low-first",
    "round-high-first",
    "round-low-first",
    "big-fixed",
    "big-high",
    "big-low",
    "small-fixed",
    "small-high",
    "small-low",
)
STOPS = tuple(range(128, 513, 64))


def score(hits, n):
    return performance(hits, n - hits)


def measure(data, mode, start, end, size, panel):
    """Equal seeds only. Keep each present replicate visible even for incomplete triples."""
    require(1 <= start <= end and size > 0 and panel in PANELS, "Bad range")
    values = []
    for seed in SEEDS:
        rows = [data.get((mode, seed, i)) for i in range(start, end + 1)]
        if any(r is None or r.get(panel) is None for r in rows):
            values.append(None)
            continue
        counts = [r[panel] for r in rows]
        require(
            all(type(x) is int and 0 <= x <= size for x in counts), "Invalid hit count"
        )
        values.append(sum(counts))
    used = [x for x in values if x is not None]
    cases = size * (end - start + 1)
    total = score(sum(used), cases * len(used))
    return dict(
        mode=mode,
        panel=panel,
        first=start,
        last=end,
        per_seed_n=cases,
        **{f"seed_{s}": x for s, x in zip(SEEDS, values, strict=True)},
        seeds=len(used),
        missing_seeds=" ".join(
            str(s) for s, x in zip(SEEDS, values, strict=True) if x is None
        ),
        status=("complete" if len(used) == 3 else "partial" if used else "missing"),
        expected_n=3 * cases,
        missing_n=(3 - len(used)) * cases,
        observed_n=total["n"],
        correct=total["correct"] if used else None,
        wrong=total["wrong"] if used else None,
        net=total["net"],
        accuracy_pct=100 * total["accuracy"] if used else None,
        normalized=total["normalized"] if len(used) == 3 else None,
    )


def counts(x):
    return {"frozen": int(x["exact"]), "fresh": int(x["fresh"])}


def add(d, key, x):
    require(key not in d and key[1] in SEEDS, "Duplicate or unknown seed")
    require(all(0 <= x[p] <= n for p, n in PANELS.items()), "Invalid outcome")
    d[key] = x


def verified_packets(folder, reference, series):
    seen = set()
    starts = {}
    contracts = {}
    for path in sorted(folder.glob("*.json")):
        doc = read(path)
        proof = doc["proof"]
        m, s, h = proof["mode"], proof["seed"], doc["horizon"]
        require(
            m in LOW
            and s in SEEDS
            and h in (128, 256)
            and path.name == f"{m}-{s}-{h}.json",
            "Mislabeled archive",
        )
        require(
            doc["columns"]
            == ["round", "tokens", "exact", "fresh", "gained", "lost", "retained"]
            and len(doc["observations"]) == h,
            "Incomplete readings",
        )
        require(
            (doc["bank"], doc["uniform"]) == (reference["bank"], reference["uniform"]),
            "Different curriculum",
        )
        base = next(
            x for x in reference["runs"] if x["seed"] == s and x["mode"] == "q4-direct"
        )
        require(
            all(
                HASH.fullmatch(proof[k])
                for k in (
                    "initial",
                    "packed_initial",
                    "contract",
                    "schedule",
                    "records",
                    "checkpoint",
                    "endpoint",
                )
            ),
            "Bad proof",
        )
        require(
            proof["checkpoint"] not in seen
            and base["initial"] == proof["initial"]
            and (h != 256 or base["schedule"] == proof["schedule"]),
            "Unmatched archive",
        )
        seen.add(proof["checkpoint"])
        require(
            starts.setdefault((m[:2], s), proof["packed_initial"])
            == proof["packed_initial"],
            "Different initial packing",
        )
        require(
            contracts.setdefault((m, s), proof["contract"]) == proof["contract"],
            "Conflicting restart contract",
        )
        prior = None
        for j, (r, t, f, n, g, l, k) in enumerate(doc["observations"], 1):
            require(
                all(type(v) is int and v >= 0 for v in (r, t, f, n, g, l, k))
                and j == r
                and t == series["bf16", s, j]["tokens"]
                and g + k == f
                and (prior is None or prior == l + k),
                "Invalid practice or transition",
            )
            key = (m, s, r)
            obs = {
                "frozen": f,
                "fresh": n,
                "tokens": t,
                "gained": g,
                "lost": l,
                "retained": k,
            }
            if key in series:
                require(series[key] == obs, "Conflicting earlier round")
            else:
                add(series, key, obs)
            prior = f


class Evidence:
    def __init__(self, folder):
        self.files = {}
        self.learn = {}
        self.skills = {}
        self.forks = {}
        self.formats = {}
        self.loops = {}
        self.width = {}
        self.later = {}
        self.folder = folder
        self.load()

    def recorded(self, path):
        self.files[str(path.relative_to(DOCS))] = file_sha256(path)
        return path

    def rows(self, path):
        with self.recorded(path).open() as f:
            yield from csv.DictReader(f)

    def load(self):
        b = DOCS / "benchmarks"
        a = DOCS / "residual"
        q = b / "q4-start256"
        ref = read(self.recorded(q / "proofs.json"))
        for m, path in [(MAIN, a / "dense512"), ("bf16", b / "uniform256")] + [
            (m, q / m) for m in Q4
        ]:
            windows(path, 512 if m == MAIN else 256)
            self.recorded(path / "decisions.json")
            for row in self.rows(path / "rounds.csv"):
                s, i = int(row["seed"]), int(row["round"])
                add(
                    self.learn,
                    (m, s, i),
                    dict(
                        **counts(row),
                        **{
                            k: int(row[k])
                            for k in ("tokens", "retained", "lost", "gained")
                        },
                    ),
                )
            if m == MAIN:
                for row in self.rows(path / "skills.csv"):
                    add(
                        self.skills,
                        (row["skill"], int(row["seed"]), int(row["round"])),
                        {
                            "frozen": int(row["correct"]),
                            "fresh": int(row["fresh_correct"]),
                        },
                    )
            else:
                self.recorded(path / "skills.csv")
        verified_packets(self.folder, ref, self.learn)
        for row in self.rows(b / "low16/rounds.csv"):
            key = (row["mode"], int(row["seed"]), int(row["round"]))
            if key in self.learn:
                require(
                    all(self.learn[key][p] == x for p, x in counts(row).items()),
                    "Earlier low-bit record changed",
                )
        for row in self.rows(b / "matrix/rounds.csv"):
            if row["group"] == "update":
                m, s, i = row["mode"], int(row["seed"]), int(row["round"])
                require(m in UPDATES and 257 <= i <= 272, "Unknown fork")
                add(self.forks, (m, s, i), counts(row))
        for m, s in {(m, s) for m, s, _ in self.forks}:
            require(
                all((m, s, i) in self.forks for i in range(257, 273)),
                "Interrupted continuation",
            )
        for row in self.rows(a / "formats256/formats.csv"):
            m, s, i = row["format"], int(row["seed"]), int(row["round"])
            f = int(row["exact"])
            require(
                m in FORMATS
                and s in SEEDS
                and 1 <= i <= 256
                and f == sum(int(row[k]) for k in SKILLS)
                and f
                == self.learn[MAIN, s, i]["frozen"]
                + int(row["gained"])
                - int(row["lost"]),
                "Bad conversion",
            )
            key = m, s, i
            require(key not in self.formats, "Repeated conversion")
            self.formats[key] = {"frozen": f}
        require(
            len(self.formats) == len(FORMATS) * 3 * 256,
            "Missing converted measurements",
        )
        for run in read(self.recorded(a / "fixture-v1/loop-scope.json"))["runs"]:
            original = run["variants"]["full1"]["answers"]
            for m, row in run["variants"].items():
                out = {}
                for p in PANELS:
                    v = row["answers"][p]
                    require(
                        v["retained"] + v["gained"] == v["exact"]
                        and v["retained"] + v["lost"] == original[p]["exact"],
                        "Replay mismatch",
                    )
                    out[p] = v["exact"]
                add(self.loops, (m, run["seed"], 512), out)

        # A width conversion leaves the training trajectory intact.
        cells = set()
        candidates = {}
        for row in self.rows(b / "q4-study/widths256.csv"):
            bits, s, k = int(row["bits"]), int(row["seed"]), row["skill"]
            v = int(row["exact"])
            a, l, g = [int(row[t]) for t in ("retained", "lost", "gained")]
            require(
                bits in (32, *range(1, 9))
                and s in SEEDS
                and k in SKILLS
                and int(row["round"]) == 256
                and (bits, s, k) not in cells
                and HASH.fullmatch(row["candidate"])
                and candidates.setdefault(s, row["candidate"]) == row["candidate"],
                "Bad converted identity",
            )
            require(
                min(a, l, g) >= 0
                and a + l == self.skills[k, s, 256]["frozen"]
                and a + g == v
                and v + l <= int(row["total"]) == (35 if k == "needle" else 32),
                "Bad converted count",
            )
            cells.add((bits, s, k))
            key = ("fp32" if bits == 32 else f"q{bits}", s, 256)
            self.width.setdefault(key, {"frozen": 0})["frozen"] += v
        require(len(cells) == 9 * 3 * 21, "Missing width")
        for row in self.rows(b / "q4-study/codecs272.csv"):
            m, s, i, c = row["arm"], int(row["seed"]), int(row["round"]), row["codec"]
            k = (m + "/" + c, s, i)
            f = int(row["exact"])
            require(
                m in ("constant", "quarter")
                and c in FORMATS
                and k not in self.later
                and f == sum(int(row[t]) for t in SKILLS)
                and f
                == self.forks[m, s, i]["frozen"]
                + int(row["gained"])
                - int(row["lost"]),
                "Bad continuation conversion",
            )
            self.later[k] = {"frozen": f}
        require(len(self.later) == 2 * 6 * 3 * 16, "Missing continuation conversion")

    def movement(self):
        """Sum item transitions without treating different rounds as independent."""
        for r in STOPS:
            hits = [self.learn[MAIN, s, i] for s in SEEDS for i in range(r - 31, r + 1)]
            counts = {
                k: sum(v[k] for v in hits) for k in ("gained", "retained", "lost")
            }
            old = sum(self.learn[MAIN, s, r - 32]["frozen"] for s in SEEDS)
            new = sum(self.learn[MAIN, s, r]["frozen"] for s in SEEDS)
            net = counts["gained"] - counts["lost"]
            require(net == new - old, "Unreconciled transitions")
            yield dict(
                first=r - 31,
                last=r,
                **counts,
                unresolved=32 * 3 * 675 - sum(counts.values()),
                net=net,
            )

    def matrix(self):
        for study, dataset, modes, ends, panels in [
            (
                "scratch",
                self.learn,
                [*NAMES, "q5-sum4", "q6-sum4", "q7-sum4", "q8-sum4"],
                range(128, 513, 32),
                PANELS,
            ),
            ("continuation", self.forks, UPDATES, range(257, 273), PANELS),
            ("conversion", self.formats, FORMATS, range(128, 257, 32), ["frozen"]),
            (
                "width",
                self.width,
                ["fp32"] + [f"q{i}" for i in range(1, 9)],
                [256],
                ["frozen"],
            ),
            (
                "continuation_conversion",
                self.later,
                sorted({m for m, _, _ in self.later}),
                range(257, 273),
                ["frozen"],
            ),
            (
                "extra_pass",
                self.loops,
                sorted({m for m, _, _ in self.loops}),
                [512],
                PANELS,
            ),
            ("skill", self.skills, SKILLS, range(128, 513, 32), PANELS),
        ]:
            for mode in modes:
                for panel in panels:
                    n = (
                        ((35 if mode == "needle" else 32) if panel == "frozen" else 8)
                        if study == "skill"
                        else PANELS[panel]
                    )
                    for end in ends:
                        yield dict(
                            study=study, **measure(dataset, mode, end, end, n, panel)
                        )
