"""Optional CUDA reference host for SSS ASCII School. No production model access."""

import argparse
import hashlib
import json
import math
import os
import shutil
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from torch import nn

from sss.suites.ascii_school.shapes import SHAPES
from sss.records import canonical, digest, file_sha256
from sss.suites.ascii_school.school import School, grade

SEED = 4201
PROFILES = {
    "small": (8, 512, 2048, 1, 1, 8, 2),
    "baseline": (12, 1024, 4864, 16, 8, 8, 2),
    "wide": (8, 1280, 4864, 16, 8, 10, 2),
    "wide14": (8, 1280, 4864, 16, 14, 10, 2),
    "thin14": (8, 1024, 4864, 16, 14, 8, 2),
    "baseline14": (12, 1024, 4864, 16, 14, 8, 2),
    "large": (12, 1280, 4864, 16, 8, 10, 2),
}


def log(event, **data):
    print(
        json.dumps(
            dict(
                event=event,
                at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                **data,
            ),
            allow_nan=False,
            separators=(",", ":"),
        ),
        flush=True,
    )


def materialize(group, device):
    width = math.ceil((max(len(s) for s, _ in group) - 1) / 16) * 16
    packed = torch.tensor(
        [list(b[:-1].ljust(width, b"\0")) for b, _ in group],
        device=device,
        dtype=torch.long,
    )
    target = torch.tensor(
        [
            [i if m else -100 for i, m in zip(b[1:], mask[1:])]
            + [-100] * (width + 1 - len(b))
            for b, mask in group
        ],
        device=device,
        dtype=torch.long,
    )
    return packed, target


class RouteUsage:
    """Count padded expert slots and the distribution including sequence padding."""

    def __init__(self):
        self.counts = None
        self.capacity = 0

    def add(self, counts, cap):
        if self.counts is None:
            self.counts = torch.zeros_like(counts)
        self.counts.add_(counts.detach())
        self.capacity += counts.numel() * cap

    def report(self, useful):
        counts = self.counts.tolist()
        assigned = sum(counts)
        if not 0 < useful <= assigned <= self.capacity:
            raise ValueError("Invalid route accounting")
        return dict(
            assigned=assigned,
            useful=useful,
            slots=self.capacity,
            per_expert=counts,
            sequence_pad=assigned - useful,
            expert_pad=self.capacity - assigned,
            useful_fraction=useful / self.capacity,
        )


def routed(x, idx, score, up, down, usage=None):
    # Each token's K routes appear exactly once. No expert capacity drops.
    e, d, _ = up.shape
    n, k = idx.shape
    labels = idx.flatten()
    order = labels.argsort(stable=True)
    which = labels[order]
    counts = torch.bincount(labels, minlength=e)
    cap = ((int(counts.max()) + 15) // 16) * 16
    if usage is not None:
        usage.add(counts, cap)
    start = counts.cumsum(0) - counts
    position = which * cap + torch.arange(n * k, device=x.device) - start[which]
    slots = torch.empty_like(position).scatter_(0, order, position)
    source = x[:, None, :].expand(-1, k, -1).reshape(-1, d)
    packed = x.new_zeros((e * cap, d))
    packed.index_copy_(0, slots, source)
    a, b = torch.bmm(packed.view(e, cap, d), up).chunk(2, dim=-1)
    raw = torch.bmm(F.silu(a) * b, down)
    y = raw.reshape(-1, d).index_select(0, slots).view(n, k, d)
    return (y.float() * score.unsqueeze(-1)).sum(1).to(x.dtype)


def check_routing():
    torch.manual_seed(11)
    n, d, f, e = 19, 8, 16, 4
    x, w, b, gate = [
        torch.randn(sh, requires_grad=True)
        for sh in [(n, d), (e, d, f * 2), (e, f, d), (n, e)]
    ]
    vals, idx = gate.topk(2, -1)
    score = vals.softmax(-1)
    actual = routed(x, idx, score, w, b)
    all_a, all_b = (x[None] @ w).chunk(2, -1)
    y = (F.silu(all_a) * all_b) @ b
    expected = (y[idx, torch.arange(n)[:, None]] * score[:, :, None]).sum(1)
    torch.testing.assert_close(actual, expected, atol=2e-5, rtol=2e-5)
    v = torch.randn_like(actual)
    g1 = torch.autograd.grad((actual * v).sum(), (x, w, b, gate), retain_graph=True)
    g2 = torch.autograd.grad((expected * v).sum(), (x, w, b, gate))
    for a, z in zip(g1, g2):
        torch.testing.assert_close(a, z, atol=3e-5, rtol=3e-5)


class Block(nn.Module):
    def __init__(self, d, f, e, k, heads, kv, depth):
        super().__init__()
        self.k, self.heads, self.kv, self.h = k, heads, kv, d // heads
        self.qkv = nn.Linear(d, d + 2 * kv * self.h, bias=False)
        self.o = nn.Linear(d, d, bias=False)
        self.gate = nn.Linear(d, e, bias=False)
        self.pre = nn.RMSNorm(d, eps=1e-5)
        self.post = nn.RMSNorm(d, eps=1e-5)
        self.up = nn.Parameter(torch.empty(e, d, 2 * f).normal_(std=1 / math.sqrt(d)))
        self.down = nn.Parameter(
            torch.empty(e, f, d).normal_(std=1 / math.sqrt(2 * depth * f))
        )

    def forward(self, x, c, s):
        batch, length, d = x.shape

        def head(t):
            return t.reshape(batch, length, -1, self.h).transpose(1, 2)

        def rotate(t):
            a, b = head(t).chunk(2, dim=-1)
            return torch.cat((a * c - b * s, a * s + b * c), -1)

        q, k, v = self.qkv(self.pre(x.float())).split(
            (d, self.kv * self.h, self.kv * self.h), -1
        )
        a = F.scaled_dot_product_attention(
            rotate(q), rotate(k), head(v), is_causal=True, enable_gqa=True
        )
        x = x + self.o(a.transpose(1, 2).reshape(batch, length, d))
        flat = self.post(x.float()).reshape(-1, d)
        with torch.autocast("cuda", enabled=False):
            val, idx = self.gate(flat).topk(self.k, dim=-1)
            score = val.softmax(-1)
        return x + routed(
            flat.to(x.dtype),
            idx,
            score,
            self.up,
            self.down,
            getattr(self, "usage", None),
        ).view_as(x)


class Model(nn.Module):
    def __init__(self, L=12, D=1024, FN=4864, E=16, K=8, Q=8, G=2):
        super().__init__()
        self.embed = nn.Embedding(128, D)
        nn.init.normal_(self.embed.weight, std=0.02)
        self.layers = nn.ModuleList([Block(D, FN, E, K, Q, G, L) for _ in range(L)])
        self.final = nn.RMSNorm(D, eps=1e-5)
        h = D // Q
        self.register_buffer("omega", 10000.0 ** (-torch.arange(0, h, 2).float() / h))

    def forward(self, tok):
        pos = torch.arange(tok.shape[1], device=tok.device)
        angle = pos[:, None] * self.omega
        dtype = (
            getattr(self, "training_dtype", torch.bfloat16)
            if self.training
            else torch.bfloat16
        )
        c, s = angle.cos().to(dtype), angle.sin().to(dtype)
        x = self.embed(tok).to(dtype)
        for layer in self.layers:
            x = layer(x, c, s)
        return F.linear(self.final(x.float()), self.embed.weight)


class Dense(nn.Module):
    def __init__(self, d, f, q, g, n):
        super().__init__()
        self.d, self.h, self.g = d, d // q, g
        self.p = nn.RMSNorm(d, eps=1e-5)
        self.qkv = nn.Linear(d, d + 2 * g * self.h, bias=False)
        self.o = nn.Linear(d, d, bias=False)
        self.post = nn.RMSNorm(d, eps=1e-5)
        self.up = nn.Linear(d, 2 * f, bias=False)
        self.down = nn.Linear(f, d, bias=False)
        for layer in [self.qkv, self.up]:
            nn.init.normal_(layer.weight, std=0.025)
        for layer in [self.o, self.down]:
            nn.init.normal_(layer.weight, std=0.02 / math.sqrt(2 * n))

    def forward(self, x, c, s):
        b, t, d = x.size()

        def split(u):
            return u.view(b, t, -1, self.h).transpose(1, 2)

        def rot(u):
            left, right = split(u).chunk(2, -1)
            return torch.cat((left * c - right * s, left * s + right * c), dim=-1)

        q, k, v = self.qkv(self.p(x.float())).split(
            (d, self.g * self.h, self.g * self.h), -1
        )
        a = F.scaled_dot_product_attention(
            rot(q), rot(k), split(v), is_causal=True, enable_gqa=True
        )
        x = x + self.o(a.transpose(1, 2).reshape(b, t, d))
        u, v = self.up(self.post(x.float())).chunk(2, -1)
        return x + self.down(F.silu(u) * v)


class Small(Model):
    def __init__(self, n, d, f, e, k, q, g):
        nn.Module.__init__(self)
        self.embed = nn.Embedding(128, d)
        nn.init.normal_(self.embed.weight, std=0.02)
        widths = (f,) * n if isinstance(f, int) else f
        if len(widths) != n:
            raise ValueError("One feed-forward width per layer required")
        self.layers = nn.ModuleList([Dense(d, width, q, g, n) for width in widths])
        self.final = nn.RMSNorm(d, eps=1e-5)
        self.register_buffer(
            "omega", 10000.0 ** (-torch.arange(0, d // q, 2).float() / (d // q))
        )


def save_checkpoint(folder, stem, state, minimum):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    free = shutil.disk_usage(folder).free
    if free < minimum:
        raise RuntimeError("Checkpoint filesystem reserve would be too low")
    path = folder / (stem + ".pt")
    tmp = folder / (stem + ".pending")
    start = time.monotonic()
    with tmp.open("xb") as f:
        torch.save(state, f)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)
    sig = file_sha256(path)
    sidecar = path.with_suffix(".sha256")
    pending = sidecar.with_suffix(".new")
    pending.write_text(f"{sig}  {path.name}\n")
    pending.replace(sidecar)
    log(
        "checkpoint",
        name=path.name,
        sha256=sig,
        bytes=path.stat().st_size,
        seconds=round(time.monotonic() - start, 3),
    )


def load_checkpoint(path):
    sig = path.with_suffix(".sha256").read_text().split()[0]
    if not sig == file_sha256(path):
        raise RuntimeError("Checkpoint fingerprint mismatch")
    return torch.load(path, map_location="cpu", mmap=True, weights_only=True)


def lr_for(step, steps, peak):
    warm = max(5, round(0.045 * steps))
    if step <= warm:
        return peak * step / warm
    return peak * (
        0.08 + 0.92 * (0.5 + 0.5 * math.cos(math.pi * (step - warm) / (steps - warm)))
    )


def identity(net):
    """Stream the named FP32 parameters and buffers in state order."""
    h = hashlib.sha256()
    for name, tensor in net.state_dict().items():
        h.update(canonical([name, str(tensor.dtype), list(tensor.shape)]))
        h.update(memoryview(tensor.detach().contiguous().cpu().numpy()).cast("B"))
    return h.hexdigest()


def batches(pairs, budget):
    # Sort inside one optimizer step. Never move a lesson across updates.
    batch = []
    for key, case in sorted(pairs, key=lambda x: -len(x[1][0])):
        if not batch:
            limit = budget // (math.ceil((len(case[0]) - 1) / 16) * 16)
            if limit < 1:
                raise ValueError("One transcript exceeds the microbatch limit")
        batch.append((key, case))
        if len(batch) == limit:
            yield batch
            batch = []
    if batch:
        yield batch


DENSE_SHAPES = {
    **SHAPES,
    "dense8": (8, 256, 1024, 1, 1, 4, 2),
    "dense125": (12, 768, 3904, 1, 1, 12, 2),
    "dense400": (24, 1024, 4672, 1, 1, 16, 2),
}


def make_net(profile, seed=SEED):
    torch.manual_seed(seed)
    with torch.device("cuda"):
        if profile in DENSE_SHAPES:
            return Small(*DENSE_SHAPES[profile])
        return (Small if profile == "small" else Model)(*PROFILES[profile])


def make_opt(net, peak):
    return torch.optim.AdamW(
        net.parameters(), lr=peak, betas=(0.9, 0.95), weight_decay=0.1, fused=True
    )


class Host:
    def __init__(self, args):
        self.args = args
        self.peak = getattr(args, "start_rate", None) or (
            0.00055 if args.profile == "small" else 0.00015
        )
        profile = getattr(args, "dense_shape", None) or args.profile
        if profile in DENSE_SHAPES and args.profile != "small":
            raise ValueError("Independent dense shapes require the dense trainer")
        self.spec = dict(
            profile=profile,
            shape=DENSE_SHAPES[profile]
            if profile in DENSE_SHAPES
            else PROFILES[profile],
            codec="ascii-v2",
            seed=getattr(args, "seed", SEED),
            lr=self.peak,
            optimizer="fused-adamw-v1",
            budget=args.budget,
            examples=args.examples,
            batch=args.batch,
            rounds=args.rounds,
        )
        if args.screen:
            self.spec["retention"] = "measurement_only"
        self.school = School(args.bank, digest(self.spec))
        self.total_steps = args.rounds * math.ceil(args.examples / args.batch)
        self.last = None
        self.step = 0
        self.round = 0
        self.net = make_net(profile, self.spec["seed"])
        self.opt = make_opt(self.net, self.peak)
        self.initial = identity(self.net)
        log(
            "fresh",
            spec=self.spec,
            params=sum(p.numel() for p in self.net.parameters()),
            initial=self.initial,
            tree=self.school.tree.identity,
            bank=digest(self.school.manifest),
            torch=torch.__version__,
        )

    def train(self, request, examples, run, parent, worker_fd):
        if (
            parent != self.last
            or [e["lesson_id"] for e in examples] != request["lesson_ids"]
        ):
            raise ValueError("Parent or lesson order mismatch")
        run.mkdir(mode=0o700)
        device = next(self.net.parameters()).device.type
        self.net.train()
        q4 = getattr(self, "q4", None)
        feedback = getattr(q4, "optimizer_step", None)
        if feedback and (
            hasattr(self, "blocks")
            or hasattr(self, "low_state")
            or hasattr(self, "wide_sums")
            or q4.step_index != self.step
        ):
            raise ValueError("Expected a matched direct Q4 optimizer boundary")
        blocks = getattr(self, "blocks", None)
        if blocks is not None and blocks.stream:
            for p in q4.params.values():
                p.data = p.new_empty(0)
        tracked = [layer for layer in self.net.layers if isinstance(layer, Block)]
        for layer in tracked:
            layer.usage = RouteUsage()
        self.round += 1
        start = time.monotonic()
        before = self.step
        nll = labels = tokens = 0
        size = request["batch_size"]
        compute = getattr(self.net, "training_dtype", torch.bfloat16)
        loss_scale = 128.0 if compute == torch.float16 else 1.0
        grouped = hasattr(self, "grouping")
        batches_log = []
        plan = (
            self.grouping(len(examples), size)
            if grouped
            else ((i, size) for i in range(0, len(examples), size))
        )
        for i, width in plan:
            if blocks is not None and blocks.stream:
                blocks.open_weight(self.net.embed.weight)
            elif q4 is not None:
                q4.expand()
            selected = examples[i : i + width]
            pairs = [
                (e["lesson_id"], (e["tokens"] + e["targets"][-1:], b"\0" + e["mask"]))
                for e in selected
            ]
            count = sum(sum(mask) for _, (_, mask) in pairs)
            tokens += sum(len(ids) for _, (ids, _) in pairs)
            labels += count
            self.opt.zero_grad(set_to_none=True)
            self.opt.param_groups[0]["lr"] = getattr(self, "schedule", lr_for)(
                self.step + 1, self.total_steps, self.peak
            )
            if grouped:
                batches_log.append(
                    dict(
                        examples=len(selected),
                        labels=count,
                        lr=self.opt.param_groups[0]["lr"],
                    )
                )
            for batch in batches(pairs, self.args.budget):
                x, y = materialize([v for _, v in batch], device)
                with torch.autocast(
                    device, dtype=compute, enabled=compute != torch.float32
                ):
                    out = self.net(x) if blocks is None else blocks.forward(x)
                    loss = F.cross_entropy(
                        out.flatten(0, 1),
                        y.flatten(),
                        ignore_index=-100,
                        reduction="sum",
                    )
                objective = loss / count
                if getattr(self, "attention_loss", None) is not None:
                    objective = objective + self.attention_loss(batch, count)
                if loss_scale != 1:
                    objective = objective * loss_scale
                objective.backward()
                del objective
                if hasattr(self, "wide_sums"):
                    self.wide_sums.collect()
                nll += float(loss.detach())
                del loss, out
            if hasattr(self, "wide_sums"):
                self.wide_sums.finish()
            if loss_scale != 1:
                with torch.no_grad():
                    for p in self.net.parameters():
                        p.grad.mul_(1.0 / loss_scale)
            if feedback:
                if not feedback(self.net, self.opt):
                    raise ValueError("Uncommitted update in a scheduled round")
            elif hasattr(self, "low_state"):
                if q4 is None or q4.mode not in (
                    "q4-direct",
                    "q1-direct",
                    "q2-direct",
                    "q3-direct",
                    "q5-direct",
                    "q6-direct",
                    "q7-direct",
                    "q8-direct",
                ):
                    raise ValueError("Expected a directly packed weight representation")
                self.low_state.step(
                    blocks if blocks is not None and blocks.stream else None
                )
            else:
                nn.utils.clip_grad_norm_(
                    self.net.parameters(), 1.0, foreach=True, error_if_nonfinite=True
                )
                if q4 is not None:
                    q4.before_step()
                self.opt.step()
            if (
                not feedback
                and q4 is not None
                and (blocks is None or not blocks.stream)
            ):
                q4.encode()
            self.step += 1
            if self.step % 16 == 0:
                log(
                    "update",
                    step=self.step,
                    round=self.round,
                    nll=nll / labels,
                    seconds=round(time.monotonic() - start, 2),
                )
        self.opt.zero_grad(set_to_none=True)
        if q4 is not None:
            q4.expand()
        if device == "cuda":
            torch.cuda.synchronize()
        seconds = time.monotonic() - start
        if self.step - before != request["steps"]:
            raise ValueError("Update budget differs")
        self.last = dict(candidate_sha256=identity(self.net))
        receipt = dict(
            **self.last,
            selection=digest(request["lesson_ids"]),
            steps=self.step - before,
            examples=len(examples),
            tokens=tokens,
            labels=labels,
            nll=nll / labels,
            seconds=seconds,
            peak_bytes=torch.cuda.max_memory_allocated() if device == "cuda" else None,
        )
        if grouped:
            receipt["batch_plan"] = batches_log
        if tracked:
            receipt["routing"] = [
                layer.usage.report((tokens - len(examples)) * layer.k)
                for layer in tracked
            ]
            for layer in tracked:
                layer.usage = None
        (run / "training.json").write_bytes(canonical(receipt))
        log("trained", round=self.round, **receipt)
        return self.last

    @torch.no_grad()
    def measure(self, net, split):
        net.eval()
        results = []
        for batch in batches(self.school.cases(split), self.args.budget):
            x, y = materialize([v for _, v in batch], "cuda")
            with torch.autocast("cuda", dtype=torch.bfloat16):
                scores = net(x)
            if not torch.isfinite(scores).all().item():
                raise ValueError("Nonfinite output")
            choices = scores.argmax(-1).cpu().tolist()
            for (key, (ids, mask)), chosen in zip(batch, choices, strict=True):
                predicted = bytes(t for t, m in zip(chosen, mask[1:]) if m)
                results.append(dict(id=key, **grade((ids, mask), predicted)))
        return results

    def assess(self, candidate, split, path, worker_fd):
        if candidate != self.last and candidate is not None:
            raise ValueError("Stale candidate")
        path.mkdir(mode=0o700)
        if candidate is None and self.last is not None:
            net = make_net(self.args.profile)
            if identity(net) != self.initial:
                raise ValueError("Initial weights changed")
        else:
            net = self.net
        results = self.measure(net, split)
        fingerprint = (
            self.initial if candidate is None else candidate["candidate_sha256"]
        )
        receipt = dict(candidate_sha256=fingerprint, split=split, records=results)
        (path / "results.json").write_bytes(canonical(receipt))
        log(
            "scored",
            split=split,
            round=self.round,
            correct=sum(v["passed"] for v in results),
            count=len(results),
            hits=sum(v["hits"] for v in results),
            labels=sum(v["labels"] for v in results),
        )
        if self.args.profile == "small" and self.round == 1 and split == "validation":
            # Resume into new objects, then compare every question before continuing.
            self.checkpoint()
            state = load_checkpoint(self.args.run / "round01.pt")
            self.net = make_net("small")
            self.net.load_state_dict(state["weights"])
            self.opt = make_opt(self.net, self.peak)
            self.opt.load_state_dict(state["optimizer"])
            if (
                identity(self.net) != fingerprint
                or self.measure(self.net, split) != results
                or any(
                    int(x["step"].item()) != self.step for x in self.opt.state.values()
                )
            ):
                raise ValueError("Round trip failed")
            log("restored", step=self.step, verified_cases=len(results))
        return results

    def checkpoint(self, research=None):
        stem = f"round{self.round:02d}"
        info = dict(
            spec=self.spec,
            tree_id=self.school.tree.identity,
            step=self.step,
            **self.last,
        )
        if research is not None:
            info["research"] = research
        weights = self.net.state_dict()
        opt = self.opt.state_dict()
        if self.args.profile == "small":
            save_checkpoint(
                self.args.run, stem, dict(**info, weights=weights, optimizer=opt), 2**30
            )
            return
        # Keep optimizer data separate from both durable weight shards.
        halves = [{}, {}]
        used = [0, 0]
        for k, t in weights.items():
            j = 0 if used[0] <= used[1] else 1
            halves[j][k] = t
            used[j] += t.numel() * t.element_size()
        files = {}
        for folder, key, part, n in [
            (self.args.run, "net0", {"weights": halves[0]}, used[0]),
            (self.args.scratch, "net1", {"weights": halves[1]}, used[1]),
            (self.args.moments, "adam", {"optimizer": opt}, sum(used) * 2),
        ]:
            folder.mkdir(mode=0o700, parents=True, exist_ok=True)
            name = stem + "-" + key
            if (folder / (name + ".pt")).exists():
                raise FileExistsError(name)
            save_checkpoint(folder, name, dict(**info, **part), n + (6 << 30))
            files[key] = (folder / (name + ".sha256")).read_text().split()[0]
        (self.args.run / (stem + ".json")).write_bytes(
            canonical(dict(**info, files=files))
        )

    def run(self):
        def evaluator(*params):
            return self.assess(*params)

        evaluator.contract_id = digest(
            dict(
                checker="ascii-exact-v2",
                mode="causal-argmax-all-stops",
                bank=digest(self.school.manifest),
            )
        )
        guard = self.school.guard(
            self.train,
            evaluator,
            round_examples=self.args.examples,
            max_rounds=self.args.rounds,
        )
        request = dict(
            skill_guard=dict(policy_id=guard.policy_id),
            lesson_ids=[],
            batch_size=self.args.batch,
            steps=self.total_steps,
        )
        result = guard(request, [], self.args.run, None, None)
        if not self.args.screen and (self.args.profile != "small" or self.round != 1):
            self.checkpoint()
        (self.args.run / "study.json").write_bytes(
            canonical(
                dict(
                    spec=self.spec,
                    parameters=sum(p.numel() for p in self.net.parameters()),
                    bank=digest(self.school.manifest),
                    initial=self.initial,
                    checkpoint_saved=not self.args.screen,
                    candidate=result["candidate_sha256"],
                )
            )
        )
        report = result["skill_guard"]
        log(
            "done",
            policy=guard.policy_id,
            steps=self.step,
            state=report["state"],
            qualified=report["qualified"],
            examples=report["total_examples"],
            candidate=result["candidate_sha256"],
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("--profile", choices=PROFILES, required=True)
    parser.add_argument("--scratch", type=Path, help="Second weights directory for MoE")
    parser.add_argument("--moments", type=Path, help="Optimizer directory for MoE")
    parser.add_argument("--budget", type=int, default=2048)
    parser.add_argument("--examples", type=int, default=2048)
    parser.add_argument("--rounds", type=int, default=10)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument(
        "--screen",
        action="store_true",
        help="One MoE round for hardware comparison. Keep receipts without saving a checkpoint.",
    )
    args = parser.parse_args()
    if args.run.exists() or args.batch <= 0 or args.budget < 1024:
        parser.error("Use a fresh run, positive batch and a budget of at least 1024")
    if args.screen:
        if args.profile == "small" or args.rounds != 1 or args.scratch or args.moments:
            parser.error(
                "Use --screen only with a one-round MoE run and no checkpoint directories"
            )
    elif args.profile != "small" and not (args.scratch and args.moments):
        parser.error("MoE checkpoints require --scratch and --moments")
    torch.set_num_threads(2)
    check_routing()
    if not torch.cuda.is_bf16_supported():
        raise RuntimeError("BF16 CUDA is required for this reference host")
    torch.cuda.set_per_process_memory_fraction(
        0.125 if args.profile == "small" else 0.92
    )
    Host(args).run()


if __name__ == "__main__":
    main()
