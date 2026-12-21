"""CPU-only scratch check of a protected attention projection in the SSS dense model."""

import argparse
import tempfile
from pathlib import Path
from types import SimpleNamespace

import torch

from sss.records import canonical, digest, file_sha256

from .ascii_q4 import pack, unpack
from .ascii_recurrent import budget, new_model, practice
from .ascii_residual import fingerprint
from .ascii_school_cuda import (
    Host,
    identity,
    load_checkpoint,
    make_opt,
    save_checkpoint,
)

KEY = "layers.0.o.weight"
ARMS = ("dynamic", "fixed", "prefix")
VERSION = "sss-prefix-1"


def codes(data):
    if data.dtype != torch.uint8 or data.ndim != 2 or data.shape[1] != 16:
        raise ValueError("Expected packed Q4")
    u = torch.stack((data & 15, data >> 4), dim=2).reshape(-1, 32)
    if (u == 0).any():
        raise ValueError("Reserved zero code")
    return u


def bounded(anchor, mask, proposal):
    """Nearest feasible offset Q4 code under one locked high prefix per scalar."""
    if (
        anchor.shape != mask.shape
        or mask.shape != proposal.shape
        or anchor.dtype != torch.uint8
        or mask.dtype != torch.uint8
        or (anchor < 1).any()
        or (anchor > 15).any()
        or not torch.isin(mask, mask.new_tensor([0, 8, 12, 14, 15])).all()
        or not torch.isfinite(proposal).all()
    ):
        raise ValueError("Invalid Q4 prefix constraint")
    lower = anchor & mask
    upper = lower | (15 - mask)
    return proposal.float().round().clamp(lower.clamp_min(1), upper).byte()


class Projection:
    """One real matrix uses Q4. Other parameters stay dense and trainable."""

    def __init__(self, net, arm):
        if arm not in ARMS:
            raise ValueError("Invalid treatment")
        self.arm = arm
        self.p = dict(net.named_parameters())[KEY]
        self.packet = pack(self.p)
        self.anchor = codes(self.packet["data"])
        self.scale = self.packet["scale"].clone()
        self.mask = torch.zeros_like(self.anchor)
        if arm == "prefix":
            self.mask[:, :8] = 15
            self.mask[:, 8:24] = 12
        self.gen = torch.Generator().manual_seed(7307)
        self.trace = []
        self.seal = fingerprint(
            [
                VERSION,
                arm,
                KEY,
                8,
                self.packet["shape"],
                self.scale,
                self.anchor,
                self.mask,
            ]
        )
        self.expand()

    def verify(self, packet):
        if (
            fingerprint(
                [
                    VERSION,
                    self.arm,
                    KEY,
                    8,
                    packet["shape"],
                    self.scale,
                    self.anchor,
                    self.mask,
                ]
            )
            != self.seal
        ):
            raise ValueError("Changed layout or anchor")
        scale = packet["scale"]
        if (
            scale.dtype != torch.float32
            or scale.shape != self.scale.shape
            or not torch.isfinite(scale).all()
            or (scale <= 0).any()
            or self.arm != "dynamic"
            and not torch.equal(scale, self.scale)
        ):
            raise ValueError("Invalid scale")
        u = codes(packet["data"])
        if u.shape != self.anchor.shape or ((u ^ self.anchor) & self.mask).any():
            raise ValueError("Changed locked code")
        return u

    @torch.no_grad()
    def expand(self):
        self.verify(self.packet)
        self.p.copy_(unpack(self.packet))

    def before_step(self):
        if not torch.equal(self.p.detach(), unpack(self.packet)):
            raise ValueError("Stale optimizer input")

    @torch.no_grad()
    def encode(self):
        old = self.verify(self.packet)
        if not torch.isfinite(self.p).all():
            raise ValueError("Nonfinite update")
        if self.arm == "dynamic":
            packet = pack(self.p, self.gen)
            proposal = codes(packet["data"])
        else:
            z = (self.p.view(-1, 32) / self.scale).clamp(-7, 7)
            low = z.floor()
            proposal = (
                low + (torch.rand(z.shape, generator=self.gen) < z - low) + 8
            ).byte()
            v = bounded(self.anchor, self.mask, proposal)
            packet = {
                "data": v[:, ::2] | (v[:, 1::2] << 4),
                "shape": self.packet["shape"],
                "scale": self.scale.clone(),
            }
        v = self.verify(packet)
        self.trace.append(
            {
                "changed": int((old != v).sum()),
                "blocked": int((proposal != v).sum()),
                "would_break": int((((proposal ^ self.anchor) & self.mask) != 0).sum()),
                "protected_violations": int(
                    (((v ^ self.anchor) & self.mask) != 0).sum()
                ),
                "scale_changes": int((packet["scale"] != self.packet["scale"]).sum()),
                "gradient_norm": float(self.p.grad.norm()),
                "movement": float((unpack(packet) - unpack(self.packet)).norm()),
            }
        )
        self.packet = packet

    def save(self):
        return {
            "version": VERSION,
            "key": KEY,
            "zero": 8,
            "seal": self.seal,
            "anchor": self.anchor,
            "mask": self.mask,
            "scale": self.scale,
            "arm": self.arm,
            "packet": self.packet,
            "rng": self.gen.get_state(),
            "trace": list(self.trace),
        }

    def restore(self, s):
        if set(s) != set(self.save()) or any(
            s[k] != v
            for k, v in (
                ("arm", self.arm),
                ("version", VERSION),
                ("key", KEY),
                ("zero", 8),
                ("seal", self.seal),
            )
        ):
            raise ValueError("Incompatible protection contract")
        if any(
            fingerprint(s[k]) != fingerprint(getattr(self, k))
            for k in ("anchor", "mask", "scale")
        ):
            raise ValueError("Changed protection policy")
        self.verify(s["packet"])
        self.gen.set_state(s["rng"])
        self.packet = s["packet"]
        self.trace = list(s["trace"])
        self.expand()


def setup(arm):
    h = Host.__new__(Host)
    h.net = new_model(4201)
    h.args = SimpleNamespace(budget=96)
    h.peak = 0.00055
    h.schedule = lambda step, total, peak: peak
    h.total_steps = 2
    h.step = h.round = 0
    h.q4 = Projection(h.net, arm)
    h.opt = make_opt(h.net, h.peak)
    h.last = {"candidate_sha256": identity(h.net)}
    return h


def scratch(folder, arm, examples):
    def advance(h, label):
        budget()
        batch = examples[h.step * 2 : (h.step + 1) * 2]
        request = {
            "lesson_ids": [e["lesson_id"] for e in batch],
            "steps": 1,
            "batch_size": 2,
        }
        h.train(request, batch, folder / label, h.last, None)

    h = setup(arm)
    start = h.last["candidate_sha256"]
    advance(h, "first")
    save_checkpoint(
        folder,
        "split",
        {
            "model": h.net.state_dict(),
            "opt": h.opt.state_dict(),
            "state": h.q4.save(),
            "rng": torch.get_rng_state(),
            "step": h.step,
            "last": h.last,
        },
        1024**3,
    )
    path = folder / "split.pt"
    expected = file_sha256(path)
    advance(h, "second")
    target = fingerprint(
        [h.net.state_dict(), h.opt.state_dict(), h.q4.save(), torch.get_rng_state()]
    )
    del h
    if file_sha256(path) != expected:
        raise ValueError("Changed checkpoint")
    saved = load_checkpoint(path)
    h = setup(arm)
    h.net.load_state_dict(saved["model"])
    if identity(h.net) != saved["last"]["candidate_sha256"] or saved["step"] != 1:
        raise ValueError("Wrong checkpoint")
    h.q4.restore(saved["state"])
    if identity(h.net) != saved["last"]["candidate_sha256"]:
        raise ValueError("Stale projection")
    h.opt.load_state_dict(saved["opt"])
    h.step = h.round = saved["step"]
    h.last = saved["last"]
    torch.set_rng_state(saved["rng"])
    advance(h, "restart")
    if target != fingerprint(
        [h.net.state_dict(), h.opt.state_dict(), h.q4.save(), torch.get_rng_state()]
    ):
        raise ValueError("Split replay differs")
    q = h.q4
    if not all(t["changed"] > 0 and t["gradient_norm"] > 0 for t in q.trace):
        raise ValueError("Inactive projection")
    return {
        "arm": arm,
        "initial": start,
        "final": identity(h.net),
        "restart": True,
        "trace": q.trace,
        "weights": q.p.numel(),
        "codes": q.packet["data"].nbytes,
        "scale": q.scale.nbytes,
        "mask_bytes": q.mask.nbytes,
        "anchor_bytes": q.anchor.nbytes,
        "extra_reference_scale": q.scale.nbytes,
        "checkpoint_bytes": path.stat().st_size,
    }


def screen(out):
    budget()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    out.mkdir(mode=0o700)
    examples = practice()[:4]
    runs = []
    for arm in ARMS:
        with tempfile.TemporaryDirectory() as tmp:
            runs.append(scratch(Path(tmp), arm, examples))
    if len({r["initial"] for r in runs}) != 1 or not all(
        r["blocked"] > 0 for r in runs[-1]["trace"]
    ):
        raise ValueError("Inconclusive protection comparison")
    report = {
        "study": VERSION,
        "seed": 4201,
        "torch": str(torch.__version__),
        "projection": KEY,
        "lesson_masks": digest([[e["lesson_id"], e["mask"].hex()] for e in examples]),
        "runs": runs,
    }
    tmp = out / "provisional.json"
    tmp.write_bytes(canonical(report))
    tmp.rename(out / "projection.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    screen(parser.parse_args().destination)
