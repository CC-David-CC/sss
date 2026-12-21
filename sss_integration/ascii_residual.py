"""Post-AdamW direct Q4 correction, with a separate, bounded residual codec."""

import hashlib
import math
import time

import torch
from torch import nn

from sss.records import canonical
from sss.suites.ascii_school.residual import ARMS, BLOCK, GROUP, VERSION, layout

from .ascii_packed import expand_ternary, gradient_pack, gradient_read, ternary
from .ascii_q4 import Q4, pack, unpack


def encode(x, arm):
    if x.dtype != torch.float32 or not x.numel() or not torch.isfinite(x).all():
        raise ValueError("Expected finite FP32 residual")
    if arm == "D":
        return None
    x = x.detach().reshape(-1)
    if arm in ("F", "H"):
        data = x.clone() if arm == "F" else x.half()
        if not torch.isfinite(data).all():
            raise OverflowError("Residual is not representable")
        return {"data": data}
    layout(arm, x.numel())
    x = torch.nn.functional.pad(x, (0, -x.numel() % GROUP)).reshape(-1, GROUP)
    pkt = ternary(x) if arm == "P2" else gradient_pack(x, int(arm[1:]))
    return {"data": pkt["data"], "scale": pkt["scale"]}


def decode(packet, arm, n, device):
    info = layout(arm, n)
    if arm == "D":
        if packet is not None:
            raise ValueError("Control has no carry")
        return None
    packed = bool(info["scales"])
    if not isinstance(packet, dict) or set(packet) != (
        {"data", "scale"} if packed else {"data"}
    ):
        raise ValueError("Missing or unexpected correction fields")
    b = packet["data"].to(device)
    dtype = {"F": torch.float32, "H": torch.float16, "P8": torch.int8}.get(
        arm, torch.uint8
    )
    if b.dtype != dtype or b.nbytes != info["payload"]:
        raise ValueError("Wrong residual storage")
    if not packed:
        if b.shape != (n,) or not torch.isfinite(b).all():
            raise ValueError("Invalid floating correction")
        return b.float()
    s = packet["scale"].to(device)
    groups = (n + GROUP - 1) // GROUP
    if (
        b.shape != (groups, 4 * info["bits"])
        or s.dtype != torch.float32
        or s.shape != (groups, 1)
        or not torch.isfinite(s).all()
        or (s <= 0).any()
    ):
        raise ValueError("Invalid packed group")
    if arm == "P2" and any(((b >> j) & 3 == 3).any() for j in (0, 2, 4, 6)):
        raise ValueError("Reserved ternary symbol")
    if arm == "P4" and (((b & 15) == 0) | ((b >> 4) == 0)).any():
        raise ValueError("Reserved Q4 symbol")
    if arm == "P8" and (b == -128).any():
        raise ValueError("Reserved Q8 symbol")
    pkt = {"shape": [groups, GROUP], "data": b, "scale": s}
    x = (expand_ternary(pkt) if arm == "P2" else gradient_read(pkt)).flatten()
    if not torch.isfinite(x).all() or (x[n:] != 0).any():
        raise ValueError("Overflow or damaged padding")
    return x[:n]


def fingerprint(obj):
    """Hash nested checkpoint values independently of memory addresses."""
    h = hashlib.sha256()

    def add(value):
        if torch.is_tensor(value):
            h.update(canonical(["tensor", str(value.dtype), list(value.shape)]))
            h.update(
                memoryview(
                    value.detach().contiguous().cpu().view(-1).view(torch.uint8).numpy()
                )
            )
        elif isinstance(value, dict):
            h.update(canonical(["dict", len(value)]))
            for k in sorted(value):
                add(k)
                add(value[k])
        elif isinstance(value, (list, tuple)):
            h.update(canonical(["seq", len(value)]))
            for x in value:
                add(x)
        else:
            h.update(canonical(["value", value]))

    add(obj)
    return h.hexdigest()


def chunks(n):
    for i in range(0, n, BLOCK * GROUP):
        yield slice(i, min(i + BLOCK * GROUP, n))


def view(packet, s):
    a, b = s.start // GROUP, s.stop // GROUP
    return {
        "data": packet["data"][a:b],
        "scale": packet["scale"][a:b],
        "shape": [s.stop - s.start],
    }


def finish(target, decoded, arm):
    """The quantization error is in weight units after the new scale is known."""
    error = target - decoded
    state = encode(error, arm)
    carry = decode(state, arm, target.numel(), target.device)
    return state, carry, error if carry is None else error - carry


def sample(before, after, tile, post, target, prior, carry, lost, weight):
    old = view(before, tile)
    new = view(after, tile)
    w = unpack(old)
    d = post.double() - w.double()
    move = weight.double() - w.double()
    change = old["data"] ^ new["data"]
    err = (
        weight.double()
        + (0 if carry is None else carry.double())
        - post.double()
        - (0 if prior is None else prior.double())
        + lost.double()
    )
    stats = torch.stack(
        [
            d.square().sum(),
            move.square().sum(),
            carry.double().square().sum() if carry is not None else d.new_zeros(()),
            lost.double().square().sum(),
            err.square().sum(),
            (weight == w).sum(),
            ((change & 15) != 0).sum() + ((change >> 4) != 0).sum(),
            (old["scale"] != new["scale"]).sum(),
            ((new["data"] & 15) == 15).sum()
            + ((new["data"] >> 4) == 15).sum()
            + ((new["data"] & 15) == 1).sum()
            + ((new["data"] >> 4) == 1).sum(),
        ]
    )
    trace = None
    if tile.start == 0:
        trace = {
            k: v[:GROUP].detach().cpu().tolist() if v is not None else [0.0] * GROUP
            for k, v in [
                ("w", w),
                ("d", d),
                ("previous", prior),
                ("target", target),
                ("next", weight),
                ("move", move),
                ("carry", carry),
                ("lost", lost),
                ("roundoff", err),
            ]
        }
        trace.update(
            scale_before=old["scale"][0].item(), scale_after=new["scale"][0].item()
        )
    return stats, trace


class Feedback(Q4):
    """Use the original Q4 generator and one call to pack per matrix."""

    def __init__(self, net, seed, arm, *, step=0, observe=0):
        super().__init__(net, "q4-direct", seed)
        if arm not in ARMS or step < 0 or observe < 0:
            raise ValueError("Invalid treatment")
        self.arm = arm
        self.step_index = step
        self.initial_step = step
        self.shape = {k: list(p.shape) for k, p in self.params.items()}
        self.dense = [k for k, p in net.named_parameters() if p.ndim < 2]
        if any(shape[-1] % GROUP for shape in self.shape.values()):
            raise ValueError("Unaligned weight layout")
        self.interval = observe
        self.carry = None
        self.events = []
        self.observer_seconds = 0.0
        self.broken = False

    @torch.no_grad()
    def convert(self):
        if self.codes:
            raise ValueError("Conversion is a one-time operation")
        super().encode(initial=True)
        if self.arm != "D":
            self.carry = {
                k: [
                    encode(p.new_zeros(t.stop - t.start), self.arm)
                    for t in chunks(math.prod(self.shape[k]))
                ]
                for k, p in self.params.items()
            }
        self.expand()

    def encode(self, initial=False):
        raise RuntimeError(
            "Use convert or optimizer_step at the committed update boundary"
        )

    @torch.no_grad()
    def optimizer_step(self, net, opt, *, skip=False):
        if self.broken or not self.codes:
            raise RuntimeError("Reload a verified checkpoint")
        if skip or not any(p.grad is not None for p in net.parameters()):
            return False
        if not isinstance(opt, torch.optim.AdamW) or any(
            hasattr(opt, k) for k in ("grad_scale", "found_inf")
        ):
            raise ValueError("Explicit AdamW commits only")
        norm = nn.utils.clip_grad_norm_(
            net.parameters(), 1.0, foreach=True, error_if_nonfinite=True
        )
        active = {
            k for k, p in self.params.items() if p.requires_grad and p.grad is not None
        }
        self.broken = True
        opt.step()
        # At this boundary p is already w+d, including the single AdamW decay.
        step = self.step_index + 1
        measure = self.interval and (step - self.initial_step - 1) % self.interval == 0
        for name, p in self.params.items():
            if name in active:
                self._commit_matrix(name, p, step, measure, norm)
            p.data = p.new_empty(0)
        self.step_index = step
        self.broken = False
        return True

    def _commit_matrix(self, k, p, step, measure, norm):
        old = self.codes[k]
        states = self.carry[k] if self.carry is not None else None
        flat = p.view(-1)
        # Keep AdamW's post-update tensor intact when sampling. Outside samples
        # use the matrix itself for the target and avoid a second FP32 matrix.
        target = p.clone() if measure and states is not None else p
        if states is not None:
            for part, s in zip(states, chunks(flat.numel()), strict=True):
                target.view(-1)[s].add_(
                    decode(part, self.arm, s.stop - s.start, p.device)
                )
        new = pack(target, self.gen)
        if not torch.isfinite(new["scale"]).all():
            raise FloatingPointError("Invalid weight")
        total = None
        if states is not None or measure:
            for i, s in enumerate(chunks(flat.numel())):
                n = s.stop - s.start
                tile = target.view(-1)[s]
                w = unpack(view(new, s))
                if states is not None:
                    prior = (
                        decode(states[i], self.arm, n, p.device) if measure else None
                    )
                    states[i], carry, lost = finish(tile, w, self.arm)
                else:
                    prior = carry = None
                    lost = tile - w
                if measure:
                    start = time.perf_counter()
                    stats, trace = sample(
                        old, new, s, flat[s], tile, prior, carry, lost, w
                    )
                    if trace is not None:
                        example = trace
                    total = stats if total is None else total + stats
                    self.observer_seconds += time.perf_counter() - start
        self.codes[k] = new
        if measure:
            vals = total.tolist()
            self.events.append(
                {
                    "step": step,
                    "layer": k,
                    "weights": flat.numel(),
                    "grad_norm": float(norm),
                    "clipped": bool(norm > 1),
                    "skipped": False,
                    **dict(
                        zip(
                            ("update", "movement", "carry", "lost", "roundoff"),
                            (math.sqrt(x) for x in vals[:5]),
                            strict=True,
                        )
                    ),
                    **dict(
                        zip(
                            (
                                "unchanged",
                                "changed_codes",
                                "changed_scales",
                                "extreme_codes",
                            ),
                            map(int, vals[5:]),
                            strict=True,
                        )
                    ),
                    "group": example,
                }
            )

    def descriptor(self):
        return {
            "version": VERSION,
            "arm": self.arm,
            "start": self.initial_step,
            "tile_groups": BLOCK,
            "shape": self.shape,
            "dense": self.dense,
        }

    def save(self):
        if self.broken or not self.codes:
            raise RuntimeError("Uncommitted step")
        state = {
            **super().save(),
            "mapping": self.descriptor(),
            "committed": self.step_index,
            "residual": self.carry,
        }
        return {**state, "checksum": fingerprint(state)}

    def restore(self, state, *, step):
        data = {key: v for key, v in state.items() if key != "checksum"}
        if (
            state.get("checksum") != fingerprint(data)
            or state.get("mapping") != self.descriptor()
            or state.get("committed") != step
            or step < self.initial_step
            or "residual" not in state
        ):
            raise ValueError("Damaged or incompatible correction checkpoint")
        carry = state["residual"]
        if self.arm == "D":
            if carry is not None:
                raise ValueError("Unexpected control state")
        else:
            if not isinstance(carry, dict) or set(carry) != set(self.params):
                raise ValueError("Missing residuals")
            for k, p in self.params.items():
                for part, s in zip(
                    carry[k], chunks(math.prod(self.shape[k])), strict=True
                ):
                    decode(part, self.arm, s.stop - s.start, p.device)
                    for field, t in part.items():
                        part[field] = t.to(p.device)
        for k, p in self.params.items():
            packet = state["codes"][k]
            if (
                packet["shape"] != self.shape[k]
                or (packet["data"] & 15 == 0).any()
                or (packet["data"] >> 4 == 0).any()
                or not torch.isfinite(packet["scale"]).all()
                or (packet["scale"] <= 0).any()
            ):
                raise ValueError("Invalid weight state")
        super().restore(state)
        self.step_index = step
        self.carry = carry
        self.broken = False
