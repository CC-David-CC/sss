"""Training-only supervision of a controller's own attention over two instructions."""

from collections import defaultdict

import torch

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.slot_learning import coefficient, validate_interval

from .controller import execute


def slot_loss(trace):
    """Mean over active decisions, including invalid actions but excluding unreachable second calls."""
    need(1 <= len(trace) <= 2 and trace[0][0].all(), "Missing first choice")
    values = []
    for j, (alive, logits) in enumerate(trace):
        need(alive.ndim == 1 and alive.dtype == torch.bool and alive.shape == trace[0][0].shape
             and logits.shape == (int(alive.sum()), 2) and len(logits) > 0, "Mismatched attention rows")
        values.append(-logits.log_softmax(-1)[:, j])
    total = torch.cat(values)
    return total.mean(), len(total)


class SlotObjective:
    def __init__(self, start):
        self.start = start
        self.actions = []
        self.aux = 0.
        self.updates = self.count = 0

    def __call__(self, policy, batch, reader, step):
        need(step == self.start + len(self.actions), "Out-of-order supervision")
        weight = coefficient(step)
        need(batch.ops.shape == (8, 2) and (batch.length == 2).all() and
             ((batch.ops == 0) | (batch.ops == 1)).all()
             and (batch.ops[:, 0] <= batch.ops[:, 1]).all(), "Forbidden program in position lessons")
        trace = [] if weight else None
        action, calls = execute(policy, batch, reader, train=True, attention=trace)
        self.actions.append(float(action.detach()))
        if not weight:
            return action, calls
        loss, count = slot_loss(trace)
        self.aux += count * float(loss.detach())
        self.count += count
        self.updates += 1
        return action + weight * loss, calls

    def finish(self, interval):
        n = len(self.actions)
        need(n == interval["steps"] == 256, "Missing training records")
        interval["selector"] = dict(first=coefficient(self.start), last=coefficient(self.start+n-1),
                                    action_ce=sum(self.actions)/n, decisions=self.count, supervised=self.updates,
                                    slot_ce=self.aux/self.count if self.count else None)
        validate_interval(interval, self.start)


class AttentionCounts:
    """Summarize all reached views, grouped by the actual program in each edit."""

    def __init__(self):
        self.rows = defaultdict(lambda: dict(reached=0, preferred=0, tied=0, correct_action=0,
                                             both=0, target_mass=0., ce_sum=0.))

    @torch.no_grad()
    def record(self, req, trace, actions):
        need(req.ops.shape[1] == 2 and (req.length == 2).all()
             and ((req.ops == 0) | (req.ops == 1)).all() and 1 <= len(trace) <= 2,
             "Two-instruction diagnostic only")
        for j, (alive, scores) in enumerate(trace):
            sequence = req.ops[alive]
            instructions = actions[alive, j]
            need(len(sequence) == len(scores) and torch.equal(alive.long(), actions[:, j, 0])
                 and torch.isfinite(scores).all(), "Invalid reached set")
            score = scores.double().log_softmax(-1)[:, j]
            picked = scores[:, j] > scores[:, 1-j]
            tied = scores[:, 0] == scores[:, 1]
            correct = (instructions[:, 1] == 0) & (instructions[:, 2] == sequence[:, j])
            program = sequence[:, 0] * 2 + sequence[:, 1]
            for index, name in enumerate(("AA", "AB", "BA", "BB")):
                subset = program == index
                row = self.rows[f"{name}/{j+1}"]
                row["reached"] += int(subset.sum())
                row["preferred"] += int((picked & subset).sum())
                row["tied"] += int((tied & subset).sum())
                row["correct_action"] += int((correct & subset).sum())
                row["both"] += int((correct & picked & subset).sum())
                row["target_mass"] += float(score[subset].exp().sum())
                row["ce_sum"] -= float(score[subset].sum())

    def summary(self):
        need(self.rows, "Missing slot observations")
        return dict(self.rows)
