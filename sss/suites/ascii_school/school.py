"""Build an owned, immutable practice bank and separate held-out checker inputs."""

import argparse
import gzip
import json
import secrets
from collections import Counter
from pathlib import Path

from sss.guard import SkillGuardRunner, SkillTree
from sss.records import canonical, digest, file_sha256

from . import NAME, SKILLS, VERSION
from .chat import chars, model_steps, parse_turn, spans, text, transcript
from .exercises import group, memory, question, rand
from .oracle import expected

SPLITS = ("practice", "validation", "blind")
CHECKER = {"name": "ascii-exact", "version": VERSION}


def verify(row):
    """Audit the generator separately from model performance."""
    if not __debug__:
        raise RuntimeError("Fixture integrity checks require assertions")
    if text(row["items"][-1]) != expected(row):
        raise ValueError("Incorrect synthetic label")
    ids, mask = transcript(row)
    next_id = 1
    for (_, target), (_, items) in zip(spans(ids, mask), model_steps(row), strict=True):
        if parse_turn(target, row["tools"], next_id) != items:
            raise ValueError("Typed turn does not round trip")
        next_id += sum(v["type"] == "function_call" for v in items)
    return ids, mask


def stream(seed, counts):
    """Do not split paired maps or value swaps between question sets."""
    seen = set()
    for split, count in zip(SPLITS, counts, strict=True):
        for name in SKILLS:
            key = f"{seed}/{split}/{name}"
            if name == "needle":
                rows = memory(512, (count + 6) // 7, key)
            elif name == "path_check":
                rows = (
                    row
                    for i in range((count + 7) // 8)
                    for row in group(key, i, 1 + i % 3)
                )
            else:
                rng = rand(key)

                def unique():
                    for i in range(count):
                        for _ in range(500):
                            row = question(rng, name, i)
                            if row["id"] not in seen:
                                yield row
                                break
                        else:
                            raise ValueError("Question space exhausted")

                rows = unique()
            for row in rows:
                if row["id"] in seen:
                    raise ValueError("Repeated question")
                seen.add(row["id"])
                yield split, row


def prepare(folder, practice=1152, checks=32):
    if not (8 <= practice <= 1536 and 8 <= checks <= 48):
        raise ValueError("Unsupported bank size")
    folder = Path(folder)
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    seed = secrets.token_hex(32)
    counts = {split: Counter() for split in SPLITS}
    from contextlib import ExitStack

    with ExitStack() as stack:
        outputs = {
            s: stack.enter_context(gzip.open(folder / (s + ".jsonl.gz"), "wb"))
            for s in SPLITS
        }
        for split, row in stream(seed, (practice, checks, checks)):
            verify(row)
            outputs[split].write(canonical(row) + b"\n")
            counts[split][row["skill"]] += 1
    manifest = dict(
        name=NAME,
        version=VERSION,
        counts=counts,
        sha256={s: file_sha256(folder / (s + ".jsonl.gz")) for s in SPLITS},
    )
    (folder / "seed").write_text(seed + "\n")
    (folder / "manifest.json").write_bytes(canonical(manifest))
    return manifest


def node(key, title, parent="ascii"):
    return dict(
        id=key,
        title=title,
        parent=parent,
        minimum_accuracy=0.9,
        practice_lesson_ids=[],
        validation=[],
        blind=[],
    )


class School:
    """Only practice records enter the lesson resolver. Checkers use opaque case IDs."""

    def __init__(self, folder, model_contract):
        folder = Path(folder)
        self.manifest = json.loads((folder / "manifest.json").read_bytes())
        if (self.manifest["name"], self.manifest["version"]) != (NAME, VERSION):
            raise ValueError("Different suite")
        self.lessons = {}
        self.checks = {}
        self.contract = model_contract
        leaves = {k: node("ascii." + k, v) for k, v in SKILLS.items()}
        seen = set()
        for split in SPLITS:
            path = folder / (split + ".jsonl.gz")
            counts = Counter()
            if file_sha256(path) != self.manifest["sha256"][split]:
                raise ValueError("Bank digest changed")
            with gzip.open(path, "rb") as src:
                for line in src:
                    row = json.loads(line)
                    key = row["skill"]
                    leaf = leaves[key]
                    counts[key] += 1
                    prompt = text(row["items"][0])
                    if prompt in seen:
                        raise ValueError("Split overlap")
                    seen.add(prompt)
                    data = verify(row)
                    if split == "practice":
                        lesson = dict(skill_id=leaf["id"], row=row)
                        identity = digest(lesson)
                        leaf["practice_lesson_ids"].append(identity)
                        self.lessons[identity] = lesson
                    else:
                        case_id = digest(row)
                        leaf[split].append(
                            dict(
                                id=row["id"],
                                prompt=prompt,
                                checker=dict(CHECKER, case_id=case_id),
                            )
                        )
                        self.checks[case_id] = data
            if dict(counts) != self.manifest["counts"][split]:
                raise ValueError("Incorrect bank coverage")
        self.tree = SkillTree(
            dict(
                schema=1,
                model_contract_id=model_contract,
                nodes=[node("ascii", "ASCII School", None), *leaves.values()],
            )
        )

    def read_lesson(self, key):
        return {"lesson": self.lessons[key]}

    @staticmethod
    def example(lesson, identity):
        if digest(lesson) != identity:
            raise ValueError("Lesson changed")
        ids, mask = transcript(lesson["row"])
        return dict(lesson_id=identity, tokens=ids[:-1], targets=ids[1:], mask=mask[1:])

    def cases(self, split):
        for case in self.tree.rows(split):
            policy = case["checker"]
            if policy != dict(CHECKER, case_id=policy["case_id"]):
                raise ValueError("Unknown grading rule")
            yield case["id"], self.checks[policy["case_id"]]

    def guard(self, native, evaluate, **limits):
        runner = SkillGuardRunner(native, self.tree, evaluate, **limits)
        runner.bind(self.read_lesson, self.example, chars, self.contract)
        return runner


def main(argv=None):
    parser = argparse.ArgumentParser(prog="sss ascii-school")
    sub = parser.add_subparsers(dest="action", required=True)
    audit = sub.add_parser(
        "audit", help="Reconcile a CUDA study and show aggregate results"
    )
    audit.add_argument("run", type=Path)
    build = sub.add_parser("prepare", help="Create a new private bank")
    build.add_argument("directory", type=Path)
    check = sub.add_parser("tree", help="Describe the frozen tree for a model contract")
    check.add_argument("directory", type=Path)
    check.add_argument("model_contract_id")
    paths = sub.add_parser(
        "paths", help="Write transfer diagnostics with four to eight hops"
    )
    paths.add_argument("file", type=Path)
    stress = sub.add_parser("needle", help="Write separate long-context diagnostics")
    stress.add_argument("file", type=Path)
    stress.add_argument(
        "--context",
        type=int,
        choices=(512, 2048, 8192, 32768, 131072, 524288, 1048576),
        required=True,
    )
    args = parser.parse_args(argv)
    if args.action == "audit":
        from .audit import summary

        data = summary(args.run)
    elif args.action == "prepare":
        data = prepare(args.directory)
    elif args.action == "tree":
        data = School(args.directory, args.model_contract_id).tree.describe()
    else:
        key = secrets.token_hex(32)
        if args.action == "paths":
            rows = (row for i in range(30) for row in group(key, i, 4 + i % 5))
        else:
            rows = memory(args.context, 1, key)
        with args.file.open("xb") as out:
            count = 0
            for row in rows:
                verify(row)
                out.write(canonical(row) + b"\n")
                count += 1
        data = dict(cases=count, diagnostic=args.action, sha256=file_sha256(args.file))
        if args.action == "needle":
            data["context"] = args.context
    print(json.dumps(data, indent=2))
    return 0


def grade(case, predicted):
    """Exact causal replay. Every supervised position, including stops, must match."""
    ids, mask = case
    targets = bytes(t for t, m in zip(ids, mask, strict=True) if m)
    if not targets or len(predicted) != len(targets):
        raise ValueError("Incomplete prediction evidence")
    hits = sum(x == y for x, y in zip(predicted, targets))
    return dict(passed=hits == len(targets), hits=hits, labels=len(targets))
