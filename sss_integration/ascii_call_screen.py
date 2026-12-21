"""Decision-only probe given a correct first call, never executed."""

import torch

from sss.suites.ascii_school.chat import CALL, END_TURN
from tools.residual.call_cues import cases, variants


@torch.no_grad()
def decisions(net, frozen):
    batch = [variants(original) for original, *_ in cases(frozen)]
    if len(batch) != 32:
        raise ValueError("Missing pair")
    choices = {}
    net.eval()
    for name in (
        "original",
        "plural",
        "blank_suffix",
        "box_and",
        "box_not",
        "boxes_and",
        "boxes_not",
    ):
        x = torch.tensor(
            [list(r[name]) for r in batch], device=next(net.parameters()).device
        )
        y = torch.cat([net(c)[:, -1].clone() for c in x.split(4)])
        if not torch.isfinite(y).all():
            raise ValueError("Invalid scores")
        choices[name] = y.argmax(-1).tolist()
    result = {
        k: {"call": v.count(CALL), "stop": v.count(END_TURN)}
        for k, v in choices.items()
    }
    for noun in ("box", "boxes"):
        result[noun + "_both"] = sum(
            a == CALL and b == END_TURN
            for a, b in zip(choices[noun + "_and"], choices[noun + "_not"], strict=True)
        )
    return result
