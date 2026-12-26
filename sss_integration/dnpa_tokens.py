"""From-scratch raw ASCII next-token reference for the route comparison."""

import argparse
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.chat import ASSISTANT, BOS, END_TURN, EOM, PAD, USER
from sss.suites.ascii_school.dnpa_generalization import panel_ids
from sss.suites.ascii_school.dnpa_lookup import PREFIX, solve
from sss.suites.ascii_school.dnpa_routes import routing_panels
from .dnpa_context import clock
from .dnpa_probe import identity
from .dnpa_regularization import save, write
from .dnpa_route_train import PARENTS, STEPS
from .dnpa_train import schedule


def encode(tables, device):
    prompts, labels, ends = [], [], []
    for t in tables:
        body = "\n".join(f"N{s:03d} R{r} N{d:03d}" for s, r, d in t.facts)
        for p in t.paths:
            header = f"{PREFIX}N{t.start:03d}. Relations: " + " ".join(f"R{x}" for x in p)
            prompt = header + ".\n" + body
            answer = solve(prompt, max_hops=5)
            tokens = [BOS, USER, *prompt.encode("ascii"), EOM, ASSISTANT]
            ends.append(len(tokens) - 1)
            prompts.append(tokens + [PAD] * (384 - len(tokens)))
            labels.append([*answer.encode("ascii"), END_TURN])
    if max(ends) + 5 > 384:
        raise ValueError("Context overflow")
    return tuple(torch.tensor(x, device=device) for x in (prompts, ends, labels))


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.attention = nn.Sequential(nn.LayerNorm(256), nn.Linear(256, 768))
        self.out = nn.Linear(256, 256)
        self.mlp = nn.Sequential(nn.LayerNorm(256), nn.Linear(256, 960), nn.GELU(), nn.Linear(960, 256))

    def forward(self, x):
        b, n, _ = x.shape
        q, k, v = self.attention(x).view(b, n, 3, 4, 64).permute(2, 0, 3, 1, 4).unbind()
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.out(a.transpose(1, 2).reshape(b, n, -1))
        return x + self.mlp(x)


class TokenModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed = nn.Embedding(128, 256)
        self.pos = nn.Embedding(384, 256)
        self.layers = nn.Sequential(*(Block() for _ in range(4)), nn.LayerNorm(256))
        self.out = nn.Linear(256, 128)

    def forward(self, tokens, at):
        x = self.embed(tokens) + self.pos(torch.arange(tokens.size(1), device=tokens.device))
        state = self.layers(x)
        return self.out(state.gather(1, at.unsqueeze(-1).expand(-1, -1, 256)))

    def teacher(self, x, end, y):
        at = end[:, None] + torch.arange(5, device=x.device)
        return self(x.scatter(1, at[:, 1:], y[:, :-1]), at)

    @torch.no_grad()
    def greedy(self, x, end):
        result = []
        for j in range(5):
            token = self(x, end[:, None] + j).argmax(-1)
            result.append(token)
            if j < 4:
                x = x.scatter(1, end[:, None] + j + 1, token)
        return torch.cat(result, 1)


def configure(device):
    torch.use_deterministic_algorithms(True)
    if device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
        torch.backends.cuda.enable_flash_sdp(False)
        torch.backends.cuda.enable_mem_efficient_sdp(False)
        torch.backends.cuda.enable_cudnn_sdp(False)


def train(seed, ids, data, root, device, reserve, smoke=False):
    torch.manual_seed(seed)
    model = TokenModel().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=.001, weight_decay=.01)
    batches = schedule(seed, 1536, 384)
    spec = dict(seed=seed, panels=ids, order=digest(batches), torch=str(torch.__version__),
                params=sum(p.numel() for p in model.parameters()), smoke=smoke)
    print(spec, flush=True)
    root.mkdir()
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    start = clock(device)
    steps = (0, 3) if smoke else STEPS
    history = []
    for i in range(steps[-1] + 1):
        if i:
            opt.zero_grad(set_to_none=True)
            indices = torch.tensor([2 * j + q for j in batches[i-1] for q in range(2)], device=device)
            loss = 0.
            for idx in indices.split(16):
                x, end, y = (a.index_select(0, idx) for a in data)
                nll = F.cross_entropy(model.teacher(x, end, y).flatten(0, 1), y.flatten()) / 4
                nll.backward()
                loss += float(nll.detach())
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
            opt.step()
            history.append(loss)
        if i in steps:
            state = dict(spec=spec, step=i, model=model.state_dict())
            if i == steps[-1]:
                state.update(optimizer=opt.state_dict(), cpu=torch.get_rng_state(),
                             cuda=torch.cuda.get_rng_state() if device == "cuda" else None)
            checksum = save(root / f"step-{i}.pt", state, reserve)
            row = dict(step=i, sha256=checksum, student=identity(model), wall_s=clock(device) - start,
                       nll=sum(history) / len(history) if history else None,
                       peak=torch.cuda.max_memory_allocated() if device == "cuda" else None)
            write(root / f"receipt-{i}.json", row)
            print(i, row["nll"], row["wall_s"], row["peak"], flush=True)
            history.clear()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--seed", type=int, choices=PARENTS, nargs="+", required=True)
    p.add_argument("--reserve", type=int, required=True)
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args()
    configure(args.device)
    groups = routing_panels()
    data = encode(groups["practice"], args.device)
    for seed in args.seed:
        train(seed, panel_ids(groups), data, args.root / f"token-{seed}", args.device,
              args.reserve, args.smoke)


if __name__ == "__main__":
    main()
