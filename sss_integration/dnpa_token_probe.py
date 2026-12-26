"""Score greedy raw-token sequences and paired edit margins from frozen states."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.dnpa_generalization import panel_ids
from sss.suites.ascii_school.dnpa_pairs import Table, contrasts
from sss.suites.ascii_school.dnpa_routes import routing_panels
from .dnpa_context import clock
from .dnpa_probe import identity, inverse_tokens
from .dnpa_regularization import read, write
from .dnpa_route_train import PARENTS, STEPS
from .dnpa_tokens import TokenModel, configure, encode
from .dnpa_train import schedule


def prepare(rows, device):
    edits = [contrasts(t, i) for i, t in enumerate(rows)]
    cases = {"original": encode([Table(t.facts, t.start, t.paths[:1]) for t in rows], device)}
    cases.update({k: encode([pairs[k][0] for pairs in edits], device) for k in edits[0]})
    return cases, [e["ids"][1] for e in edits], torch.tensor([len(t.paths[0]) for t in rows], device=device)


def chunks(fn, *arrays):
    return torch.cat([fn(*parts) for parts in zip(*(x.split(32) for x in arrays), strict=True)])


def logp(model, inputs, target):
    logits = chunks(model.teacher, *inputs[:2], target)
    return logits.log_softmax(-1).gather(-1, target.unsqueeze(-1)).squeeze(-1).sum(-1)


@torch.no_grad()
def evaluate(model, prepared, device):
    cases, inverse, hops = prepared
    start = clock(device)
    predictions = {k: chunks(model.greedy, *v[:2]) for k, v in cases.items()}
    hits = {k: (v == cases[k][2]).all(-1) for k, v in predictions.items()}
    base = cases["original"]
    edits = {"original": dict(count=len(hops), correct=int(hits["original"].sum()))}
    true = logp(model, base, base[2])
    for name, x in cases.items():
        if name == "original":
            continue
        generated = predictions[name]
        if name == "ids":
            generated = inverse_tokens(generated, inverse)
        item = dict(correct=int(hits[name].sum()), both=int((hits[name] & hits["original"]).sum()),
                    flips=int((generated != predictions["original"]).any(-1).sum()))
        if name in ("key", "relation", "needed"):
            before = true - logp(model, base, x[2])
            after = logp(model, x, base[2]) - logp(model, x, x[2])
            item.update(before=float(before.mean()), after=float(after.mean()),
                        directional=int(((before > 0) & (after < 0)).sum()))
        edits[name] = item
    alt = cases["relation"]
    nll = -torch.cat([true, logp(model, alt, alt[2])]).mean() / 5
    answers = torch.stack((hits["original"], hits["relation"]), 1)
    groups = torch.stack(list(hits.values())).all(0)
    return dict(count=answers.numel(), correct=int(answers.sum()), both=int(answers.all(1).sum()),
                by_hop=[int(answers[hops == h].sum()) for h in range(1, int(hops.max()) + 1)],
                edits=edits, nll=float(nll), all_correct=int(groups.sum()),
                groups_mask=groups.int().tolist(), answers_mask=answers.flatten().int().tolist(),
                probe_s=clock(device) - start)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--seed", type=int, choices=PARENTS, nargs="+", required=True)
    args = p.parse_args()
    device = args.device
    configure(device)
    groups = routing_panels()
    ids = panel_ids(groups)
    prepared = {k: prepare(groups[k], device) for k in ("heldout", "long")}
    model = TokenModel().to(device).eval()
    evaluate(model, prepare(groups["validation"][:36], device), device)
    for seed in args.seed:
        root = args.root / f"token-{seed}"
        training, observations = [], []
        for step in STEPS:
            row = json.loads((root / f"receipt-{step}.json").read_text())
            state = read(root / f"step-{step}.pt", row["sha256"])
            spec = state["spec"]
            model.load_state_dict(state["model"])
            if (state["step"] != step or row["step"] != step or spec["seed"] != seed
                    or spec["smoke"] or spec["order"] != digest(schedule(seed, 1536, 384))
                    or spec["panels"] != ids or identity(model) != row["student"]):
                raise ValueError("Unmatched token control")
            results = {k: evaluate(model, v, device) for k, v in prepared.items()}
            observations.append(dict(step=step, **results))
            training.append(row)
            print(seed, step, [(v["correct"], v["all_correct"]) for v in results.values()], flush=True)
        write(root / "replay.json", dict(training=dict(spec=dict(spec, arm="token"), rows=training,
                                                      wall_s=row["wall_s"]), observations=observations))


if __name__ == "__main__":
    main()
