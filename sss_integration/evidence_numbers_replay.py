"""Read-only endpoint audit, with free decoding and a separate count transfer test."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import file_sha256, digest
from sss.suites.ascii_school.evidence_numbers import panels
from .arithmetic_probe import load_model
from .evidence_numbers import Reader, pack, summary
from .story_dialogue_corpus import encode


@torch.inference_mode()
def generate(reader, data):
    board, q, answer, target = data
    route = reader.scores(board)
    predicted = route.argmax(1)
    tokens = board[:, :0]
    for _ in range(answer.size(1)):
        logits = reader.read(board, q, tokens, route)
        tokens = torch.cat((tokens, logits[:, -1].argmax(-1)[:, None]), dim=1)
    correct = ((tokens == answer) | (answer == -100)).all(1)
    return predicted == target, correct


def transfer(dev):
    # Test a different target color on exactly the same lists. Use every
    # original with different red and blue totals in the requested packet.
    for row in dev[::5]:
        if row["kind"] == "count":
            values = dict(row["rows"])[row["owner"]]
            blue = values.count("blue")
            if blue != row["answer"]:
                yield row, dict(row, answer=blue)


def check(root, corpus, start):
    folder = root/f"routed-cpu-{start}"
    records = list(map(json.loads, folder.with_suffix(".log").read_text().splitlines()))
    config, end = records[0]["design"], records[-1]
    path = folder/"step-384.pt"
    if file_sha256(path) != end["checkpoint"]:
        raise ValueError("Checkpoint integrity")
    state = torch.load(path, weights_only=True, map_location="cpu")
    if digest(state["config"]) != digest(config) or state["step"] != 384 or end["step"] != 384:
        raise ValueError("Incompatible endpoint")
    parent = root/"pilot-packet"/("initial.pt" if start == "zero" else "dialogue-1024.pt")
    net, vocab = load_model(corpus, parent, config["source"])
    reader = Reader(net)
    reader.load_state_dict(state["reader"])
    reader.eval()
    dev = panels()[1]
    if digest(dev) != config["validation"]:
        raise ValueError("Changed questions")
    for kind in ("story", "count"):
        data = pack([r for r in dev if r["kind"] == kind], vocab, "cpu")
        location, answers = generate(reader, data)
        for key, flags in (("location", location), ("learned", answers), ("joint", location & answers)):
            if summary(flags) != end[kind][key]:
                raise ValueError("Greedy replay disagreement")
    red, blue = zip(*transfer(dev), strict=True)
    data = pack(blue, vocab, "cpu")
    color, = encode(b"blue", vocab)[:-1]
    data[1][:, 2] = color
    found, original = generate(reader, pack(red, vocab, "cpu"))
    selected, changed = generate(reader, data)
    if not torch.equal(found, selected):
        raise ValueError("Wrong branch")
    return dict(count=len(red), correct_red=int(original.sum()), correct_blue=int(changed.sum()),
                both=int((original & changed).sum()), right_owner=int(found.sum()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("corpus", type=Path)
    a = p.parse_args()
    print(json.dumps({start: check(a.root, a.corpus, start) for start in ("zero", "continue")}))
