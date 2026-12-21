"""Check whether practice-derived directions recover missing recurrent gradients."""

import argparse
import json
import tempfile
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from sss.records import digest, file_sha256
from sss.suites.ascii_school.depth_review import validate
from sss.suites.ascii_school.school import School, verify
from torch.nn.attention import SDPBackend, sdpa_kernel

from .ascii_bit_screen import BANK
from .ascii_protection import KEY
from .ascii_recurrent import budget, new_model, repeated
from .ascii_residual_fixture import immutable_copy
from .ascii_school_cuda import identity, materialize


class Repeat(torch.nn.Module):
    def __init__(self, net):
        super().__init__()
        self.net = net

    def forward(self, tokens):
        return repeated(self.net, tokens, 2, 2)


def basis(rows, rank, seed):
    """Use sample-space PCA. Never construct the parameter covariance matrix."""
    data = rows.double()
    centered = data - data.mean(0)
    values, vectors = torch.linalg.eigh(centered @ centered.T)
    if rank < 1 or rank >= len(rows) or values[-rank] <= values[-1] * 1e-10:
        raise ValueError("Insufficient PCA rank")
    principal = (vectors[:, -rank:].flip(1).T @ centered) / values[-rank:].flip(
        0
    ).sqrt()[:, None]
    g = torch.Generator().manual_seed(seed)
    noise = torch.randn((rows.shape[1], rank), generator=g, dtype=torch.float64)
    random = torch.linalg.qr(noise, mode="reduced").Q.T
    axes = torch.zeros_like(principal)
    axes[torch.arange(rank), torch.randperm(rows.shape[1], generator=g)[:rank]] = 1
    for v in (principal, random, axes):
        torch.testing.assert_close(
            v @ v.T, torch.eye(rank, dtype=v.dtype), rtol=1e-7, atol=1e-7
        )
    return {"pca": principal, "isotropic": random, "coordinates": axes}, (
        values[-rank:].flip(0) / values.sum()
    ).tolist()


def objective(z, y):
    ce = F.cross_entropy(z.double().transpose(1, 2), y, reduction="none")
    return (ce.sum(1) / (y != -100).sum(1)).mean()


def reverse(net, x, y):
    p = dict(net.named_parameters())[KEY]
    p.requires_grad_(True)
    result = []
    before = None
    for k in [1, 2]:
        z = repeated(net, x, 2, k)
        if before is not None:
            if not torch.equal(z.detach(), before):
                raise ValueError("Forward mismatch")
        else:
            before = z.detach()
        (grad,) = torch.autograd.grad(objective(z, y), p)
        result.append(grad.flatten().double())
    return result


def correct(net, bank, seed, rank):
    start = time.perf_counter()
    train, query = bank
    rows = []
    for x, y in train:
        short, full = reverse(net, x, y)
        rows.append(full - short)
    bases, explained = basis(torch.stack(rows), rank, seed)
    fit = time.perf_counter() - start
    result = []
    model = Repeat(net)
    p = dict(net.named_parameters())[KEY]

    def loss(w):
        return objective(
            torch.func.functional_call(model, {"net." + KEY: w}, (query[0],)), query[1]
        )

    start = time.perf_counter()
    short, full = reverse(net, *query)
    reverse_seconds = time.perf_counter() - start
    denom = (full - short).square().sum()
    if denom <= 0:
        raise ValueError("No missing direction")
    with torch.no_grad():
        ref = float(loss(p))
        radius = 0.001 * float(p.norm())

        @torch.no_grad()
        def actual(v):
            return float(loss(p - radius * (v / v.norm()).float().reshape_as(p))) - ref

        for name, vecs in bases.items():
            approx = short.clone()
            elapsed = 0.0
            worst = 0.0
            for i, v in enumerate(vecs, 1):
                start = time.perf_counter()
                _, dot = torch.func.jvp(loss, (p.detach(),), (v.float().reshape_as(p),))
                elapsed += time.perf_counter() - start
                direct = v @ full
                torch.testing.assert_close(dot.double(), direct, rtol=2e-4, atol=2e-6)
                worst = max(worst, abs(float(dot - direct)))
                # Forward AD follows the whole recurrence. Add the missing
                # component only, because the suffix has already been applied.
                approx.add_(v, alpha=float(dot - v @ short))
                if i in (1, 2, 4, rank):
                    result.append(
                        {
                            "method": name,
                            "rank": i,
                            "recovered": float(
                                1 - (full - approx).square().sum() / denom
                            ),
                            "seconds": elapsed,
                            "max_error": worst,
                            "delta": actual(approx),
                            "basis_bytes": i * v.nbytes,
                        }
                    )
    return {
        "fit_seconds": fit,
        "reverse_seconds": reverse_seconds,
        "explained": explained,
        "initial_loss": ref,
        "radius": radius,
        "short_delta": actual(short),
        "full_delta": actual(full),
        "missing_norm": float(denom.sqrt()),
        "records": result,
    }


def main():
    p = argparse.ArgumentParser()
    for arg in ("bank", "parents", "output"):
        p.add_argument(arg, type=Path)
    args = p.parse_args()
    budget()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    if file_sha256(args.bank / "manifest.json") != BANK:
        raise ValueError("Wrong lesson bank")
    school = School(args.bank, digest(["directional", 1]))
    panels = []
    for skill in ("ascii.count", "ascii.equal"):
        panels.append(
            [
                (i, verify(s["row"]))
                for i, s in school.lessons.items()
                if s["skill_id"] == skill
            ][:7]
        )
    train = [item for panel in panels for item in panel[:5]]
    probe = [item for panel in panels for item in panel[5:7]]
    if len({i for i, _ in train + probe}) != 14:
        raise ValueError("Practice panel mismatch")
    ids = digest([i for i, _ in train + probe])
    data = (
        [materialize([v], "cpu") for _, v in train],
        materialize([v for _, v in probe], "cpu"),
    )
    pilots = validate(
        json.loads(
            (
                Path(__file__).parents[1] / "docs/residual/fixture-v1/p4.json"
            ).read_bytes()
        )
    )
    reports = []
    for r in pilots[::3]:
        seed = r["seed"]
        source = args.parents / f"p4-{seed}" / f"p4-{seed}-1-1" / "parent.pt"
        net = new_model(seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        with tempfile.TemporaryDirectory() as tmp:
            raw = immutable_copy(source, Path(tmp) / "copy.pt", r["checkpoint"])
            net.load_state_dict(raw["weights"])
            del raw
        before = identity(net)
        if before != r["rounds"][-1]["candidate"]:
            raise ValueError("Wrong trained state")
        with sdpa_kernel(SDPBackend.MATH):
            rec = correct(net, data, seed, 8)
        if identity(net) != before:
            raise ValueError("Intervention changed model")
        reports.append(
            dict(seed=seed, items=ids, matrix=KEY, source=r["checkpoint"], **rec)
        )
        print(seed, digest(reports[-1]), flush=True)
    with args.output.open("x") as f:
        f.write(json.dumps(reports, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
