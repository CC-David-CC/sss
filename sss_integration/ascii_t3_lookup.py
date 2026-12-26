"""Read-only CPU or allocated GPU evaluation of verified T=3 endpoint copies."""

import argparse
import json
from pathlib import Path
import time

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.chat import CALL, END_TURN
from sss.suites.ascii_school.t3_lookup import CASES, lookup_panel
from .ascii_recurrent import new_model, repeated
from .ascii_school_cuda import identity, load_checkpoint


INITIAL = {
    5211: "d38132b852f0d9b61f5d4e7abb5f358012d6772b45996ab22de3df716c6c11cc",
    5212: "e3fafc5492374f2bf2c5e668ee6ab874387c074c8f034ae55ef9a17336924c39",
    5213: "6ba1b01edf444db856a3eb65ac5cd8ec3ffeabd373b6f3eefad51c308b3fed6a",
}


def normalize(tokens):
    stopped = (tokens == END_TURN).long().cumsum(1)
    return tokens.masked_fill(torch.nn.functional.pad(stopped[:, :-1], (1, 0)) > 0, -1)


@torch.no_grad()
def predict(net, loops, tokens):
    prefix, truth = tokens[:, :-7], tokens[:, -7:]
    output = prefix
    for _ in range(7):
        logits = repeated(net, output, loops, 1)[:, -1]
        if not torch.isfinite(logits).all():
            raise ValueError("Nonfinite output")
        output = torch.cat((output, logits.argmax(-1, keepdim=True)), 1)
    generated = normalize(output[:, -7:])

    def logp(x, y):
        logits = repeated(net, torch.cat((x, y[:, :-1]), 1), loops, 1)[:, -7:]
        return logits.log_softmax(-1).gather(2, y.unsqueeze(2)).squeeze(2).sum(1)
    alt = truth.clone()
    alt[0::6] = truth[1::6]
    alt[1::6] = truth[0::6]
    alt[2::6] = truth[0::6]
    margin = logp(prefix, truth) - logp(prefix, alt)
    return generated, margin


@torch.no_grad()
def evaluate(net, loops, pairs, device):
    tokens = torch.tensor([list(x) for x, _ in pairs], device=device)
    pieces = [predict(net, loops, part) for part in tokens.split(12)]
    y, margin = [torch.cat(parts) for parts in zip(*pieces)]
    hits = (y == tokens[:, -7:]).all(-1).view(-1, 6)
    base = y[::6]
    edits = {}
    for i,name in enumerate(CASES[1:],1):
        row = dict(correct=int(hits[:, i].sum()), both=int((hits[:, 0] & hits[:, i]).sum()),
                   flips=int((base != y[i::6]).any(1).sum()))
        if i <= 2:
            before, after = margin[::6], -margin[i::6]
            row.update(before=float(before.mean()), after=float(after.mean()),
                       directional=int(((before > 0) & (after < 0)).sum()))
        edits[name] = row
    return dict(count=len(base), correct=int(hits[:, 0].sum()), groups=int(hits.all(1).sum()),
                first=int((base[:, 0] == tokens[::6, -7]).sum()), calls=int((base[:,0] == CALL).sum()),
                edits=edits, mask=hits.all(1).int().tolist())


def endpoint(round_number):
    if type(round_number) is not int or round_number not in (16, 32):
        raise ValueError("Unsupported endpoint")
    return dict(round=round_number, step=64*round_number)


def load(source, seed, k, *, round_number=16):
    expected = endpoint(round_number)
    if seed not in INITIAL or k not in (1, 2, 3):
        raise ValueError("Unknown seed or credit length")
    sig = source.with_suffix(".sha256")
    if any(p.is_symlink() or p.stat().st_nlink != 1 or p.stat().st_mode & 0o222 for p in (source,sig)):
        raise ValueError("Require read-only copies")
    checksum = file_sha256(source)
    if sig.read_text().split() != [checksum, source.name]:
        raise ValueError("Unverified source")
    state = load_checkpoint(source)
    meta = state["meta"]
    spec = meta["depth_screen"]
    if (meta["initial"] != INITIAL[seed] or any(meta[key] != value for key, value in expected.items())
            or spec["forward"] != 3 or spec["backward"] != k or spec["precision"] != "fp32"
            or spec["physical"] != 8 or spec.get("scope", "full") != "full"):
        raise ValueError("Wrong treatment")
    if round_number == 32:
        # Bind the continuation to the independent training receipt at seal time.
        pin = source.with_name("endpoint.json")
        if (pin.is_symlink() or not pin.is_file() or pin.stat().st_nlink != 1
                or pin.stat().st_mode & 0o222 or json.loads(pin.read_bytes()) != dict(
                    expected, seed=seed, k=k, checkpoint=checksum,
                    candidate=meta["candidate"]["candidate_sha256"])):
            raise ValueError("Wrong or missing endpoint pin")
    model = new_model(seed)
    model.load_state_dict(state["weights"])
    model.eval_dtype = torch.float32
    candidate = identity(model)
    if candidate != meta["candidate"]["candidate_sha256"]:
        raise ValueError("Candidate mismatch")
    return model.eval(), candidate, checksum


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, choices=(5211,5212,5213), required=True)
    p.add_argument("--k", type=int, choices=(1, 2, 3), required=True)
    p.add_argument("--round", type=int, choices=(16, 32), default=16)
    p.add_argument("--device", choices=("cpu","cuda"), default="cpu")
    p.add_argument("--split", choices=("validation","heldout"), required=True)
    args = p.parse_args()
    if args.out.exists():
        raise ValueError("Require a new output")
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(2)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one allocated GPU")
        torch.cuda.set_per_process_memory_fraction(.55)
    net,candidate,checksum = load(args.source, args.seed, args.k, round_number=args.round)
    net.to(args.device)
    start = time.monotonic()
    results = {}
    for tool in (False, True):
        pairs = lookup_panel(args.split, tool)
        key = "declared" if tool else "plain"
        results[key] = dict(panel=digest([list(t) for t,_ in pairs]),
                            passes=[evaluate(net,l,pairs,args.device) for l in (1,2,3)])
        print(key, [x["correct"] for x in results[key]["passes"]], flush=True)
    if file_sha256(args.source) != checksum:
        raise ValueError("Changed copy")
    with args.out.open("x") as f:
        json.dump(dict(seed=args.seed,k=args.k,split=args.split,device=args.device,
                       candidate=candidate,checkpoint=checksum,results=results,
                       seconds=time.monotonic()-start,
                       **(endpoint(args.round) if args.round != 16 else {})), f, allow_nan=False)


if __name__ == "__main__":
    main()
