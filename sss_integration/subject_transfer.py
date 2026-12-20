"""Frozen validation only. Score without opening practice or blind files."""

import argparse
import gzip
import json
from pathlib import Path
from collections import Counter
import torch
from sss.records import file_sha256
from sss.suites.ascii_school.subjects import SKILLS
from sss.suites.ascii_school.chat import transcript
from sss_integration.ascii_school_cuda import make_net, load_checkpoint, identity
from sss_integration.ascii_research import score


def validation(folder):
    meta = json.loads((folder / "manifest.json").read_bytes())
    path = folder / "validation.jsonl.gz"
    if meta["version"] != 1 or file_sha256(path) != meta["sha256"]["validation"]:
        raise ValueError("Subject suite changed")
    with gzip.open(path, "rb") as f:
        rows = [json.loads(line) for line in f]
    ids = {r["id"]: r["skill"] for r in rows}
    if len(rows) != len(ids) or Counter(ids.values()) != Counter(
        dict.fromkeys(SKILLS, 32)
    ):
        raise ValueError("Invalid subject panel")
    return ids, [(r["id"], transcript(r)) for r in rows]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("checkpoints", nargs="+", type=Path)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(0.08)
    ids, pairs = validation(args.folder)
    net = make_net("small")
    for path in args.checkpoints:
        state = load_checkpoint(path)
        net.load_state_dict(state["weights"])
        sha = identity(net)
        if state["meta"]["candidate"]["candidate_sha256"] != sha:
            raise ValueError("Candidate changed")
        hits, loss = score(net, pairs, 2048)
        counts = Counter(ids[k] for k in hits)
        print(
            json.dumps(
                dict(
                    candidate=sha,
                    round=state["meta"]["round"],
                    exact=len(hits),
                    total=len(ids),
                    loss=loss,
                    skills={k: counts[k] for k in SKILLS},
                )
            ),
            flush=True,
        )
