"""Learn digit membership with two overlapping reads of a shared packet."""

import torch
from torch import nn
from torch.nn import functional as F

from sss.suites.ascii_school.chat import END_TURN
from sss.suites.ascii_school.dnpa_compose import ARMS, bits, requests, resolve
from .dnpa_context import clock, step_optimizer
from .dnpa_field_train import address, losses
from .dnpa_probe import logp

LEARNED = ARMS[2:]


def encode(rows, transfer, device, edit="original"):
    def tensor(x):
        return torch.tensor(x, device=device)
    query, truth, target = [], [], []
    flip = int(edit in ("tag", "joint"))
    for i, row in enumerate(rows):
        a, b = row["queries"][transfer] if "queries" in row else requests(i, transfer)
        if edit == "request":
            a ^= 1
        if edit == "joint":
            a, b = a ^ 7, b ^ 7
        tag = row["tag"] ^ flip
        query.append([bits(a), bits(b)])
        truth.append([bits(a ^ (7*tag)), bits(b ^ (7*tag))])
        target.append([[78, *(48+x for x in resolve(row["pair"], q, tag)), END_TURN] for q in (a, b)])
    return dict(facts=tensor([r["facts"] for r in rows]), start=tensor([r["start"] for r in rows]),
                paths=tensor([[r["path"]+(-1,)*(3-len(r["path"]))] for r in rows]),
                tags=tensor([r["tags"] for r in rows]) ^ flip, values=tensor([r["values"] for r in rows]),
                query=tensor(query), route=tensor(truth), answer=tensor(target))


def read(net, pair, mask):
    # Either two reader requests or the eight possible compositions.
    digits = net.digit(pair)
    mix = torch.lerp(digits[:, None, :, 0], digits[:, None, :, 1], mask[..., None])
    return net.producer(mix.flatten(-2))


def expectation(net, pair, soft, target):
    with torch.no_grad():
        masks = soft.new_tensor([bits(i) for i in range(8)])
        code = read(net, pair, masks[None])
        score = losses(net, code[:, None].expand(-1, 2, -1, -1),
                       target[:, :, None].expand(-1, -1, 8, -1))
    p = soft[:, :, None]
    probability = torch.where(masks.bool(), p, 1-p).prod(-1)
    return (probability * score).sum(-1).mean()


class Run:
    def __init__(self, net, seed, arm, device):
        if arm not in ARMS:
            raise ValueError("Unknown routing arm")
        self.net, self.arm, self.device, self.step = net, arm, device, 0
        torch.manual_seed(5000+seed)
        self.policy = nn.Sequential(nn.Linear(7, 64), nn.GELU(), nn.Linear(64, 6)).to(device)
        self.opt = torch.optim.AdamW(self.policy.parameters(), lr=.01, weight_decay=.01)

    def predict(self, inputs, *, practice):
        return self.policy(inputs).view(-1, 2, 3)

    def routes(self, data, *, practice=False):
        pair, index = address(self.net, data)
        tag = data["tags"].gather(1, index[:, None])
        x = torch.cat((data["query"].flatten(1), tag), -1).float()
        logits = self.predict(2*x-1, practice=practice)
        if self.arm == "whole":
            logits = logits.mean(-1, keepdim=True).expand_as(logits)
        if self.arm == "exclusive":
            delta = logits[:, 0]-logits[:, 1]
            logits = torch.stack((delta, -delta), 1)
        soft = logits.sigmoid()
        hard = (logits > 0).float()
        if self.arm == "exclusive":
            hard[:, 1] = 1-hard[:, 0]
        if self.arm == "fixed":
            hard = data["query"].float()
        if self.arm == "oracle":
            hard = data["route"].float()
        return pair, logits, soft, hard

    def update(self, data):
        net = self.net
        self.opt.zero_grad(set_to_none=True)
        pair, logits, soft, hard = self.routes(data, practice=True)
        target = data["answer"]
        exact = expectation(net, pair, soft, target)
        ste = hard + (soft-soft.detach())
        sampled = losses(net, read(net, pair, ste), target).mean()
        objective = sampled
        if self.arm == "soft":
            objective = losses(net, read(net, pair, soft), target).mean()
        if self.arm == "expected":
            objective = exact
        if self.arm == "warm":
            objective = sampled + max(0., 1-self.step/16)*F.binary_cross_entropy_with_logits(
                logits, data["route"].float())
        if self.arm in LEARNED:
            ref, = torch.autograd.grad(exact, logits, retain_graph=True)
            estimate, = torch.autograd.grad(sampled, logits, retain_graph=True)
            objective.backward()
            step_optimizer(self.opt, self.policy.parameters())
            norms = [float(v) for v in ((estimate*ref).sum(), estimate.square().sum(),
                                        ref.square().sum(), (estimate-ref).square().sum())]
            if self.arm in ("exclusive", "whole"):
                norms = None  # Enumeration assumes independent memberships.
        else:
            norms = None
        self.step += 1
        return dict(nll=float(sampled.detach()), objective=float(objective.detach()), moments=norms)

    def restore(self, saved, spec):
        if saved["spec"] != spec or not 0 <= saved["step"] <= 48:
            raise ValueError("Wrong run")
        self.policy.load_state_dict(saved["weights"])
        self.opt.load_state_dict(saved["opt"])
        self.step = saved["step"]
        torch.set_rng_state(saved["cpu"])
        if self.device == "cuda":
            torch.cuda.set_rng_state(saved["cuda"])

    def state(self, spec):
        return dict(spec=spec, step=self.step, weights=self.policy.state_dict(), opt=self.opt.state_dict(),
                    cpu=torch.get_rng_state(), cuda=torch.cuda.get_rng_state() if self.device == "cuda" else None)


@torch.no_grad()
def evaluate(run, panels):
    start = clock(run.device)
    net = run.net
    edits = {}
    for name, data in panels.items():
        pair, _, _, hard = run.routes(data)
        code = read(net, pair, hard)
        y = net.greedy(code)
        target = data["answer"]
        hit = (y == target).all(-1)
        ll = logp(net, code, target)
        if name == "original":
            route = data["route"].float()
            shared = (route[:, 0] == route[:, 1]).sum(1)
            base, truth, h, correct, prob, gates = y, target, code, hit, ll, hard
            groups = hit.all(1)
            assigned = (hard == route).all(-1).all(-1)
            forced = net.greedy(read(net, pair, route))
            shuffled = net.greedy(read(net, pair, hard.roll(73, 0)))
            result = dict(readers=hit.sum(0).tolist(), both=int(groups.sum()), nll=float(-ll.mean()/5),
                          routes=int(assigned.sum()), forced=int((forced == truth).all(-1).all(-1).sum()),
                          shuffled=int((shuffled == truth).all(-1).all(-1).sum()),
                          membership=int((hard[:, 0] == hard[:, 1]).sum()))
            continue
        groups &= hit.all(1)
        changed = (target != truth).any(-1)
        expected = data["query"].new_tensor([name in ("key", "relation", "needed", "request", "tag"),
                                             name in ("key", "relation", "needed", "tag")])
        if not torch.equal(changed, expected.bool().expand_as(changed)):
            raise ValueError("Wrong edited answer")
        e = dict(both=(hit & correct).sum(0).tolist(), flips=(y != base).any(-1).sum(0).tolist(),
                 route_flips=(hard != gates).any(-1).sum(0).tolist(),
                 state_delta=(code-h).norm(dim=-1).mean(0).tolist())
        if changed.any():
            a = prob-logp(net, h, target)
            b = logp(net, code, truth)-ll
            e.update(before=a.mean(0).tolist(), after=b.mean(0).tolist(),
                     directional=((a > 0) & (b < 0)).sum(0).tolist())
        edits[name] = e
    result.update(both_mask=correct.all(1).int().tolist(), groups=int(groups.sum()), mask=groups.int().tolist(), edits=edits,
                  overlap=[[int((shared == j).sum()), int((groups & (shared == j)).sum())] for j in range(4)])
    result["probe_s"] = clock(run.device) - start
    return result
