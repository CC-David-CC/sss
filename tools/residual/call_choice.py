"""Probe stop vs continue with equal-length instructions. No tool execution."""

import csv
import sys
from pathlib import Path
from statistics import mean

from sss.suites.ascii_school.chat import (
    ASSISTANT,
    CALL,
    END_CALL,
    END_TURN,
    EOM,
    USER,
    call,
    compact,
    payload,
)
from sss.suites.ascii_school.residual_report import require


def prompts(a, b):
    if a == b:
        raise ValueError("Need distinct labels")
    return [f"Read box {a} {op} {b}." for op in ("and", "not")]


def prefix(ids, prompt, a):
    start = ids.index(USER)
    result = (
        ids[: start + 1]
        + prompt.encode("ascii")
        + bytes([EOM, ASSISTANT, CALL])
        + compact(payload(call(1, "read_box", label=a))).encode("ascii")
        + bytes([END_CALL])
    )
    require(result.count(CALL) == 1 and result[-1] == END_CALL, "Invalid prefix")
    return result


def cases(panel):
    import re

    for skill, (ids, mask) in panel.values():
        if skill != "tool_pair":
            continue
        prompt = ids[ids.index(USER) + 1 : ids.index(EOM, ids.index(USER))].decode()
        match = re.fullmatch(
            r"Read boxes ([A-Z][0-9]) and ([A-Z][0-9])\. Give both words in that order\.",
            prompt,
        )
        require(match is not None, "Unknown template")
        a, b = match.groups()
        original = prefix(ids, prompt, a)
        require(
            ids.startswith(original + bytes([CALL])) and mask[len(original)],
            "Wrong boundary",
        )
        yield [original, *[prefix(ids, p, a) for p in prompts(a, b)]]


def run(bank, path, pin):
    import torch

    from sss.suites.ascii_school.attention import validation
    from sss_integration.ascii_head_screen import PIN
    from tools.residual.needle_move import file_sha256, load_checkpoint, new_model

    torch.set_num_threads(1)
    require(
        file_sha256(bank / "manifest.json") == PIN and file_sha256(path) == pin,
        "Pin mismatch",
    )
    batch = list(cases(validation(bank)))
    require(len(batch) == 32, "Incomplete panel")
    net = new_model(4201).eval().requires_grad_(False)
    net.eval_dtype = torch.float32
    net.load_state_dict(load_checkpoint(path)["weights"])
    pred = []
    for name, group in zip(("original", "and", "not"), zip(*batch), strict=True):
        x = torch.tensor([list(i) for i in group])
        logits = torch.cat([net(chunk)[:, -1].clone() for chunk in x.split(4)])
        require(torch.isfinite(logits).all(), "Invalid logits")
        picks = logits.argmax(-1).tolist()
        pred.append(picks)
        yield [
            pin,
            name,
            picks.count(CALL),
            picks.count(END_TURN),
            len(picks) - picks.count(CALL) - picks.count(END_TURN),
            mean((logits[:, CALL] - logits[:, END_TURN]).tolist()),
            sum(a == CALL and b == END_TURN for a, b in zip(*pred[1:]))
            if name == "not"
            else "",
        ]


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "checkpoint",
            "instruction",
            "continue",
            "stop",
            "other",
            "mean_call_minus_stop_logit",
            "both_correct",
        ]
    )
    w.writerows(run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]))
