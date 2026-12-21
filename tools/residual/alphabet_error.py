"""CPU FP32 first differing byte on each sealed endpoint's fresh sorting panel."""

import json
import sys
from collections import Counter
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.school import stream, verify
from sss_integration.ascii_school_cuda import materialize

from .scratch_receipt import (
    PIN,
    expand_binary,
    identity,
    load_checkpoint,
    new_model,
    pinned,
    read,
    require,
    unpack,
)


def bucket(answer, target, pred):
    start = target.index(answer)
    for j, (x, y) in enumerate(zip(target, pred, strict=True)):
        if x == y:
            continue
        i = j - start
        if not 0 <= i < len(answer):
            return "wrapper"
        if x == 32:
            return "separator"
        if i == 0 or answer[i - 1] == 32:
            return "initial" + str(answer[:i].count(b" ") + 1)
        return "inside"
    return "exact"


@torch.no_grad()
def main(bank, archives, receipt):
    require(file_sha256(bank / "manifest.json") == PIN, "Bank")
    seed, arm, n = (receipt[k] for k in ("seed", "arm", "end"))
    d = archives / f"transfer-v2-{n}" / f"{seed}-{arm}-quarter-q4"
    path = d / (read(d / "head.json")["slot"] + ".pt")
    require(pinned(path) == receipt["checkpoint"], "Checkpoint")
    state = load_checkpoint(path)
    model = new_model(seed)
    decode = {"stay": expand_binary, "jump": unpack}[arm]
    model.load_state_dict(
        {**state["weights"], **{k: decode(v) for k, v in state["q4"]["codes"].items()}}
    )
    model.eval()
    require(identity(model) == receipt["rounds"][-1]["candidate"], "Candidate")
    panel = read(d / f"r{n:06d}/assessment.json")["fresh"]
    key = digest([read(bank / "manifest.json"), n, "fresh-v1"])
    out = Counter()
    for split, row in stream(key, (32, 8, 8)):
        if split != "practice":
            break
        if row["skill"] != "alphabet" or row["id"] not in panel:
            continue
        x, y = materialize([verify(row)], "cpu")
        logits = model(x)
        require(torch.isfinite(logits).all(), "Logits")
        pos = y != -100
        category = bucket(
            text(row["items"][-1]).encode("ascii"),
            bytes(y[pos].tolist()),
            logits.argmax(-1)[pos].tolist(),
        )
        out[category] += 1
    require(out.total() == 8, "Panel")
    print(json.dumps({"seed": seed, "arm": arm, "end": n, "first_error": out}))


if __name__ == "__main__":
    torch.set_num_threads(1)
    for p in sys.argv[3:]:
        main(Path(sys.argv[1]), Path(sys.argv[2]), read(Path(p)))
