"""Supervised shared controller. Only the caller sees the table and returned symbol."""

from dataclasses import dataclass
import math
import time

import torch
from torch import nn
from torch.nn import functional as F

from sss.suites.ascii_school.learned.curriculum import READINGS, SEEDS, lesson_blocks
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from sss.records import digest
from ..dnpa_probe import identity


DATES = tuple(READINGS)
SETTINGS = dict(width=64, attention=32, tokens=4, positions=8, batch=8, adamw_lr=.001,
                decay=.01, betas=[.9, .999], eps=1e-8, clip=1., seed_offset=180000,
                steps=list(DATES), action_fields=["table", "relation", "source", "final"],
                loss="equal CE over all four fields of reached calls", supervised=True)


class Policy(nn.Module):
    """Attention over the entire ordered program. No loop count or cursor input."""

    def __init__(self):
        super().__init__()
        self.symbol = nn.Embedding(4, 24)
        self.key = nn.Embedding(12, 8)
        self.query = nn.Linear(64, 32)
        self.address = nn.Linear(32, 32)
        self.cell = nn.GRUCell(32+8+1, 64)
        self.head = nn.Linear(64+32, 8)
        self.register_buffer("positions", torch.eye(8))

    def memory(self, sequence):
        need(sequence.ndim == 2 and 2 <= sequence.size(1) <= 8, "Malformed program")
        valid = sequence != -1
        token = self.symbol(sequence.clamp_min(0))
        pos = self.positions[:sequence.size(1)].expand(len(token), -1, -1)
        bank = torch.cat((token, pos), -1)
        return bank, torch.tanh(self.address(bank)), valid

    def forward(self, memory, initial, status, state, *, expose_scores=False):
        bank, addresses, valid = memory
        score = torch.einsum("bd,bld->bl", self.query(state), addresses)/math.sqrt(32)
        score = score.masked_fill(~valid, -torch.inf)
        context = torch.einsum("bl,bld->bd", score.softmax(-1), bank)
        state = self.cell(torch.cat((context, self.key(initial), status.float().unsqueeze(1)), -1), state)
        logits = self.head(torch.cat((state, context), -1)).view(-1, 4, 2)
        return (logits, state, score) if expose_scores else (logits, state)


def fresh_policy(seed):
    need(seed in SEEDS, "Unregistered controller seed")
    torch.manual_seed(seed+SETTINGS["seed_offset"])
    model = Policy()
    return model, optimizer(model)


def optimizer(model):
    return torch.optim.AdamW(model.parameters(), lr=SETTINGS["adamw_lr"], eps=SETTINGS["eps"],
                             betas=tuple(SETTINGS["betas"]), weight_decay=SETTINGS["decay"], foreach=False)


@dataclass
class Requests:
    table: torch.Tensor
    key: torch.Tensor
    ops: torch.Tensor
    order: torch.Tensor
    length: torch.Tensor

    def __len__(self):
        return len(self.table)

    def slice(self, a, b):
        return Requests(*(t[a:b] for t in (self.table, self.key, self.ops, self.order, self.length)))


def requests(rows):
    """No gold answer, target key or pointer is part of the request."""
    tags, keys, programs, order = zip(*rows, strict=True)
    lengths = list(map(len, programs))
    longest = max(lengths)
    need(2 <= min(lengths) <= longest <= 8 and all(k in range(12) for k in keys)
         and all(0 <= v < 4 for seq in programs for v in seq), "Bad instruction")
    padded = [(*seq, *([-1]*(longest-len(seq)))) for seq in programs]
    return Requests(*map(torch.tensor, (tags, keys, padded, order, lengths)))


class Census:
    """Sealed actual free calls, indexed exclusively by the actions taken. CPU, no speed claim."""

    def __init__(self, tokens):
        # episode, source table, order, field (next key, final), relation, key, (symbol, stop)
        need(tokens.ndim == 7 and tokens.shape[2:] == (2, 2, 2, 12, 2)
             and tokens.size(1) in (1, 2) and tokens.dtype == torch.long, "Wrong census")
        self.tokens = tokens
        self.tables = tokens.size(1)
        self.lookups = 0

    def __call__(self, req, ids, table, rel, key, final, state):
        need(state is None, "A discrete census has no latent channel")
        self.lookups += len(ids)
        return self.tokens[req.table[ids], table, req.order[ids], final, rel, key], None


def execute(policy, req, reader, *, train=False, oracle=None, trace=False, intervention="unchanged",
            attention=None):
    """Execute only selected actions. Terminal decisions never trigger a second attempt.

    The supervised labels apply after the decision, for reached steps only. The
    supplied control uses the decoded register. Only the named oracle diagnostic
    overrides that register. All controller feedback comes from a real stopped
    read. Terminated rows may be tensor padding but can never cause a call.
    """
    size, limit = req.ops.shape
    need(attention is None or (policy is not None and type(attention) is list and not attention),
         "Expected a fresh observer on a learned controller")
    need(not train or (policy is not None and oracle is None and intervention == "unchanged"), "Invalid lesson")
    need(oracle is None or policy is None, "Oracle input to a policy")
    need(intervention in ("unchanged", "shift"), "Unknown token intervention")
    if policy is not None:
        memory = policy.memory(req.ops)
        h = torch.zeros(size, 64)
    else:
        need(not train, "Control is not a learner")
    alive = torch.ones(size, dtype=torch.bool)
    status = torch.zeros(size, dtype=torch.long)
    returned = torch.full_like(req.key, -1)
    state = None
    logits, labels, traced = [], [], []
    reached = 0
    for j in range(limit):
        if not alive.any():
            break
        if policy is not None:
            if attention is None:
                field, h = policy(memory, req.key, status, h)
            else:
                field, h, score = policy(memory, req.key, status, h, expose_scores=True)
            chosen = field.detach().argmax(-1)
            if attention is not None:
                # Observe only reached decisions after choosing. No label or pass index enters the policy.
                attention.append((alive, score[alive]))
            if train:
                # Teacher labels are never injected into the dynamics.
                task = req.ops[:, j]
                gold = torch.stack((task//2, task % 2, torch.full_like(task, int(j > 0)),
                                    (req.length == j+1).long()), dim=1)
                logits.append(field[alive])
                labels.append(gold[alive])
        else:
            task = req.ops[:, j]
            chosen = torch.stack((task//2, task % 2, torch.full_like(task, int(j > 0)),
                                  (req.length == j+1).long()), dim=1)
        table, rel, source, final = chosen.unbind(1)
        register = returned
        if j and oracle is not None:
            register = oracle[:, j-1]
        if j and intervention == "shift":
            register = torch.where(register >= 0, (register+1) % 12, register)
        key = torch.where(source.bool(), register, req.key)
        executable = alive & (key >= 0) & (key < 12) & (table < reader.tables) & (table >= 0)
        ids = executable.nonzero().flatten()
        responses = torch.full((size, 2), -1, dtype=torch.long)
        if len(ids):
            result, state = reader(req, ids, table[ids], rel[ids], key[ids], final[ids],
                                   None if state is None else (state, source[ids]))
            responses[ids] = result
            reached += len(ids)
        symbol, stop = responses.unbind(1)
        valid = executable & (stop == STOP) & (symbol >= final*PAYLOAD) & (symbol < final*PAYLOAD+12)
        if trace:
            traced.append(torch.cat((alive[:, None], chosen, key[:, None], responses,
                                     executable[:, None], valid[:, None]), dim=1))
        returned = torch.where(valid & ~final.bool(), symbol, -1)
        status = (returned >= 0).long()
        alive = (returned >= 0) & (req.length > j+1)
    if train:
        loss = F.cross_entropy(torch.cat(logits).flatten(0, 1), torch.cat(labels).flatten())
        return loss, reached
    need(trace, "Evaluation requires raw attempts")
    return torch.stack(traced, 1), reached


def lesson(seed, arm, updates=12288):
    rows = [(t, k, ops, 0) for t, k, ops in lesson_blocks(seed, arm, updates)]
    return requests(rows), digest(rows)


def learn(model, opt, data, reader, start, end, *, objective=None):
    need(0 <= start < end <= len(data)//8, "Bad interval")
    model.train()
    then = time.monotonic()
    count, losses, norms = 0, [], []
    for step in range(start, end):
        batch = data.slice(8*step, 8*(step+1))
        opt.zero_grad(set_to_none=True)
        if objective is None:
            loss, calls = execute(model, batch, reader, train=True)
        else:
            loss, calls = objective(model, batch, reader, step)
        loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), SETTINGS["clip"], error_if_nonfinite=True)
        opt.step()
        losses.append(float(loss.detach()))
        norms.append(float(norm))
        count += calls
    opt.zero_grad(set_to_none=True)
    model.eval()
    return dict(steps=end-start, requests=8*(end-start), lookups=count, loss=sum(losses)/len(losses),
                norm=sum(norms)/len(norms), seconds=time.monotonic()-then, model=identity(model))
