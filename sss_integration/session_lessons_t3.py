"""Read-only development check for the three-pass ASCII model. CPU only."""

import argparse
import json
from pathlib import Path

import torch

from sss.foundations import reference, check
from sss.records import file_sha256
from sss.session_lessons import panel, report, choices, choice_report
from sss.suites.ascii_school.chat import message, transcript, BOS, USER, EOM, ASSISTANT, chars
from .ascii_recurrent import repeated
from .ascii_school_cuda import materialize
from .ascii_t3_lookup import endpoint, load


@torch.no_grad()
def evaluate(net, model):
    cases = panel()
    pairs = []
    for case in cases:
        answer = reference(case)
        if not check(case, answer):
            raise ValueError("Reference failed the independent session check")
        pairs.append(transcript(dict(tools=[], items=[
            message("user", case.prompt), message("assistant", answer)])))
    results = {}
    for i in range(0, len(pairs), 3):
        x, y = materialize(pairs[i:i+3], "cpu")
        logits = repeated(net, x, 3, 1)
        if not torch.isfinite(logits).all():
            raise ValueError("Nonfinite model output")
        # Correct prefix at every position. Grade only the complete answer and stop.
        good = ((logits.argmax(-1) == y) | (y == -100)).all(-1)
        for case, passed in zip(cases[i:i+3], good.tolist(), strict=True):
            results[case.identity] = passed
    return report(model, results, "ascii-t3-causal-argmax-through-stop")


@torch.no_grad()
def recognize(net, model):
    rows = choices()
    replies = []
    ties = 0
    for i in range(0, len(rows), 8):
        block = rows[i:i+8]
        prompts = [bytes([BOS, USER])+chars(r["prompt"])+bytes([EOM, ASSISTANT]) for r in block]
        x = torch.tensor([list(p) for p in prompts])
        logits = repeated(net, x, 3, 1)[:, -1, [ord("A"), ord("B")]]
        if not torch.isfinite(logits).all():
            raise ValueError("Nonfinite choice logits")
        for row, (a, b) in zip(block, logits.tolist(), strict=True):
            ties += int(a == b)
            answer = "A" if a > b else "B" if b > a else ""
            replies.append(dict(id=row["id"], answer=answer))
    return dict(choice_report(model, replies, "forced-A-or-B"), ties=ties)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("copies", type=Path)
    parser.add_argument("--k", type=int, choices=(1, 2, 3), nargs="+", default=[1, 2, 3])
    parser.add_argument("--choice", action="store_true")
    parser.add_argument("--round", type=int, choices=(16, 32), default=16)
    args = parser.parse_args()
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    for k in args.k:
        for seed in (5211, 5212, 5213):
            source = args.copies / f"{seed}-{k}" / "slot0.pt"
            net, candidate, checksum = load(source, seed, k, round_number=args.round)
            result = (recognize if args.choice else evaluate)(net, candidate)
            if file_sha256(source) != checksum:
                raise ValueError("Checkpoint changed")
            stamp = endpoint(args.round) if args.round != 16 else {}
            print(json.dumps(dict(result, seed=seed, k=k, checkpoint=checksum, **stamp)), flush=True)


if __name__ == "__main__":
    main()
