"""Measurement-only AdamW replay. Keep per-microbatch sums and moments independently selectable."""

import torch


class LowState:
    def __init__(self, opt, gradients=False, moments=False, *, fresh=False):
        if len(opt.param_groups) != 1 or not isinstance(opt, torch.optim.AdamW):
            raise ValueError("Expected one AdamW group")
        self.opt = opt
        self.params = opt.param_groups[0]["params"]
        self.dtype = torch.bfloat16 if gradients else torch.float32
        self.store = torch.bfloat16 if moments else torch.float32
        self.acc = {}
        self.handles = []
        for p in self.params:
            if p.dtype != torch.float32 or bool(opt.state[p]) == fresh:
                raise ValueError(
                    "Expected consistent AdamW initialization and FP32 parameters"
                )
            self.convert(p, self.store)
            self.handles.append(p.register_post_accumulate_grad_hook(self.collect))

    def convert(self, p, dtype):
        state = self.opt.state[p]
        if not state:
            return
        for k in ("exp_avg", "exp_avg_sq"):
            state[k] = state[k].to(dtype)

    @torch.no_grad()
    def collect(self, p):
        self.add(p, p.grad)
        p.grad = None

    @torch.no_grad()
    def add(self, p, grad):
        if p in self.acc:
            self.acc[p].add_(grad.to(self.dtype))
        else:
            self.acc[p] = grad.to(self.dtype)

    def read(self, p, consume=False):
        return self.acc.pop(p) if consume else self.acc[p]

    @torch.no_grad()
    def step(self, stream=None):
        if len(self.acc) != len(self.params):
            raise ValueError("Missing gradients")
        norms = torch.stack(
            [
                torch.linalg.vector_norm(self.read(p), dtype=torch.float32)
                for p in self.params
            ]
        )
        total = torch.linalg.vector_norm(norms)
        if not total.isfinite():
            raise FloatingPointError("Nonfinite norm")
        scale = (1 / (total + 1e-6)).clamp(max=1.0)
        group = self.opt.param_groups[0]
        try:
            for p in self.params:
                group["params"] = [p]
                if stream is not None:
                    stream.open_weight(p)
                p.grad = self.read(p, True).float().mul_(scale)
                self.convert(p, torch.float32)
                self.opt.step()
                p.grad = None
                self.convert(p, self.store)
                if stream is not None:
                    stream.close_weight(p)
        finally:
            group["params"] = self.params

    def close(self):
        for h in self.handles:
            h.remove()


class WideSums:
    """Only sum FP32 microbatch gradients in double. Clip and optimize in FP32."""

    def __init__(self, net):
        self.params = list(net.parameters())
        self.acc = {}

    @torch.no_grad()
    def collect(self):
        for p in self.params:
            if p.grad is None or p.grad.dtype != torch.float32:
                raise ValueError("Expected all FP32 gradients")
            if p in self.acc:
                self.acc[p].add_(p.grad)
            else:
                self.acc[p] = p.grad.double()
            p.grad = None

    @torch.no_grad()
    def finish(self):
        for p in self.params:
            p.grad = self.acc.pop(p).float()
