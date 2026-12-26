"""Inspect content and form on the original 48 questions without exporting replies."""

import argparse
import json
from pathlib import Path

import torch

from sss.suites.ascii_school.move_dialogue import source, VOCAB
from .story_dialogue import TextModel, boundary_ids
from .move_dialogue import generate


def parts(decoded, target):
    """Check required words independent of their position or any additional words."""
    result = {}
    pred = decoded[:, 49:]
    gold = target[:, 49:]
    def count(values):
        return int(values.sum())
    now = target[:, 37] == VOCAB["now"]
    stop = VOCAB["<end>"]
    active = (pred == stop).cumsum(1) == 0
    def present(items):
        return ((pred == items[:, None]) & active).any(1)
    who = present(target[:, 50])
    item = present(target[:, 53])
    old = present(target[:, 56])
    current = present(target[:, 59])
    required = who & item & old & (~now | current)
    result.update(actor=count(who), toy=count(item), source=count(old), destination=count(current & now),
                  all_words=count(required), because=count(pred[:, 0] == VOCAB["because"]),
                  stopped=count((pred == stop).any(1)), question=count(
                      (decoded[:, 40:45] == target[:, 40:45]).all(1)),
                  exact=count((pred == gold).all(1)))
    return result


@torch.inference_mode()
def probe(root):
    original = torch.tensor([g[0] for g in source()[1]])
    for arch in ("packet", "sequence"):
        model = TextModel(arch == "packet", boundary_ids(root/"corpus")).eval()
        for arm, point in (("early", 640), ("early", 1152), ("always", 1152)):
            folder = root/"out"/f"move-{arch}-{arm}"
            state = torch.load(folder/f"step-{point}.pt", map_location="cpu", weights_only=True)
            if (state["head"]["model"], state["head"]["arm"], state["step"]) != (arch, arm, point):
                raise ValueError("Incorrect checkpoint")
            model.load_state_dict(state["net"])
            generated = generate(model, original, 62)
            print(json.dumps(dict(model=arch, arm=arm, step=point,
                                  **parts(generated, original))), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    probe(p.parse_args().root)
