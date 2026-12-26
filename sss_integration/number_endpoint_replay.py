"""CPU free generation on the saved language and packet endpoints."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.move_dialogue import VOCAB
from sss.suites.ascii_school.number_stories import bank
from sss.suites.ascii_school.requested_color import questions
from .arithmetic_probe import load_model
from .evidence_numbers import Reader, color_pack
from .evidence_numbers_replay import generate
from .story_dialogue_corpus import encode


def endpoint(root, name):
    folder = root/"out"/name
    header, *rows = map(json.loads, folder.with_suffix(".log").read_text().splitlines())
    config = header["design"]
    checkpoint = folder/"step-12288.pt"
    if rows[-1]["step"] != 12288 or file_sha256(checkpoint) != rows[-1]["checkpoint"]:
        raise ValueError("Wrong endpoint")
    state = torch.load(checkpoint, weights_only=True, map_location="cpu")
    if digest(state["config"]) != digest(config) or state.get("cursor", state.get("step")) != 12288:
        raise ValueError("Different design")
    prefix = "pilot" if config["seed"] == 7310 else f"seed-{config['seed']}"
    parent = root/"out"/f"{prefix}-{config['model']}"
    source = "initial.pt" if config["start"] == "zero" else "dialogue-1024.pt"
    net, vocab = load_model(root/"corpus", parent/source, config["source"])
    if "reader" in state:
        reader = Reader(net)
        reader.load_state_dict(state["reader"])
        return reader.eval(), vocab
    net.load_state_dict(state["net"])
    return net.eval(), vocab


@torch.inference_mode()
def addition(net, vocab, examples):
    hits = []
    for question, answer in examples:
        ids = [VOCAB["<user>"], *encode(question.encode(), vocab)[:-1], VOCAB["<bot>"]]
        expected = encode(answer.encode(), vocab)[:-1]+[VOCAB["<end>"]]
        for _ in expected:
            ids.append(int(net(torch.tensor([ids]), last=True).argmax(-1)))
        hits.append(int(ids[-len(expected):] == expected))
    return hits


def replay(root):
    dev = bank()[1]
    examples = [dev[key][0] for key in ("addition", "words")]
    if examples != [("What is 2+2?", "4"), ("What is two plus two?", "4")]:
        raise ValueError("Wrong questions")
    data = questions()
    result = {}
    for seed, model in [(7310, "sequence"), (7310, "packet"), (7311, "packet"), (7312, "packet")]:
        for start in ("zero", "continue"):
            name = f"num-{seed}-{model}-{start}-mixed"
            net, vocab = endpoint(root, name)
            result[name] = addition(net, vocab, examples)
    for start in ("zero", "continue"):
        for suffix in ("", "-varied"):
            name = f"route-7310-{start}-taught{suffix}"
            reader, vocab = endpoint(root, name)
            located, passed = generate(reader, color_pack(data, vocab, "cpu"))
            flags = passed.view(48, 3)
            result[name] = dict(found=int(located.view(48, 3).all(1).sum()),
                                by_color=flags.sum(0).tolist(), groups=int(flags.all(1).sum()))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    print(json.dumps(replay(p.parse_args().root), sort_keys=True))
