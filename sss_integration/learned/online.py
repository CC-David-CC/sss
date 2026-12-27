"""Online frozen single-call adapter with a single key-embedding transfer boundary."""

from contextlib import contextmanager
from collections import defaultdict

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.structured_teaching import ASK, STOP
from ..dnpa_probe import identity
from .controller import Census, requests


def register(net, symbols, logits, mode, edit="unchanged"):
    """Only valid keys enter the transport. Invalid rows are rejected by the caller."""
    need(mode in ("token", "onehot", "latent") and edit in ("unchanged", "zero", "shift", "donor"),
         "Not a registered channel")
    need(symbols.ndim == 1 and torch.all((0 <= symbols) & (symbols < 12)).item(), "Invalid register")
    E = net.token.weight[:12]
    prob = logits[:, :12].float().softmax(-1)
    need(torch.isfinite(prob).all().item(), "Non-finite probabilities")
    p = prob.roll(1, -1) if edit == "shift" else prob
    hard = (symbols+1) % 12 if edit == "shift" else symbols
    if mode == "token":
        state = F.embedding(hard, E)
    elif mode == "onehot":
        state = F.one_hot(hard, 12).to(E.dtype) @ E
    else:
        state = p.to(E.dtype) @ E
    if edit == "zero":
        state.zero_()
    entropy = -(prob*prob.clamp_min(1e-30).log()).sum(-1)
    return state, entropy, prob.max(-1).values


@contextmanager
def inject(net, supplied, active):
    """Replace exactly position 0 before role/position additions, for symbol and stop."""
    if supplied is None:
        yield
        return
    def replace(_module, args, output):
        need(len(args) == 1 and args[0].ndim == 2 and args[0].size(1) in (99, 100), "Wrong boundary")
        value = output.clone()
        value[active, 0] = supplied[active]
        return value
    handle = net.token.register_forward_hook(replace)
    try:
        yield
    finally:
        handle.remove()


def donor_map(req, ids, emitted):
    """Deterministic within-step match on program, row order, episode and distinct emitted key."""
    pools, take = defaultdict(list), {}
    for i in ids:
        tag = int(req.table[i]), tuple(req.ops[i].tolist()), int(req.order[i])
        pools[tag].append(i)
    for pool in pools.values():
        for i in pool:
            take[i] = next((j for j in pool if emitted[i] != emitted[j] and req.key[i] != req.key[j]), -1)
    return take


class Live:
    """One request batch at a time. Only the selected operation indexes the table."""

    def __init__(self, net, episodes, mode="plain", edit="unchanged", batch=32):
        need(not net.training and all(not p.requires_grad for p in net.parameters()), "Mutable reader")
        need(mode in ("plain", "token", "onehot", "latent") and (mode != "plain" or edit == "unchanged"),
             "Wrong representation")
        self.net, self.mode, self.edit = net, mode, edit
        self.batch = batch
        self.device = net.token.weight.device
        self.tables = len(episodes[0])
        self.episodes = episodes
        self.rows = torch.tensor(episodes, dtype=torch.long).reshape(len(episodes), self.tables, 2, 96)
        self.calls, self.batches = 0, 0
        self.traces = []

    def reset(self):
        self.traces = []

    @torch.inference_mode()
    def __call__(self, req, ids, table, rel, key, final, prior):
        state = None
        active = torch.zeros(len(ids), dtype=torch.bool)
        if prior is not None:
            old, source = prior
            state = old[ids.to(self.device)]
            active = source.bool()
            # No emitted identity can reach the model on the vector path.
            key = torch.where(active, torch.zeros_like(key), key)
        x = torch.cat((key[:, None], rel[:, None]+12,
                       self.rows[req.table[ids], table, req.order[ids]],
                       torch.where(final.bool(), ASK, 30)[:, None]), -1)
        outputs, scores = [], []
        for i in range(0, len(ids), self.batch):
            sl = slice(i, i+self.batch)
            u = x[sl].to(self.device)
            with inject(self.net, None if state is None else state[sl], active[sl].to(self.device)):
                logits = self.net(u)[-1][0][:, 0]
                symbol = logits.argmax(-1)
                stop = self.net(u, None, symbol)[-1][0][:, 1].argmax(-1)
            outputs.append(torch.stack((symbol, stop), -1).cpu())
            scores.append(logits[:, :12])
            self.batches += 1
        out = torch.cat(outputs)
        self.calls += len(ids)
        if self.mode == "plain":
            return out, None
        good = (final == 0) & (out[:, 1] == STOP) & (out[:, 0] >= 0) & (out[:, 0] < 12)
        valid = ids[good]
        state = self.net.token.weight.new_zeros((len(req), self.net.token.weight.size(1)))
        record = dict(valid=valid.tolist(), entropy=[], top=[], different=[], donors={})
        if good.any():
            symbols = out[good, 0].to(self.device)
            logits = torch.cat(scores)[good.to(self.device)]
            values, entropy, top = register(self.net, symbols, logits, self.mode, self.edit)
            record.update(entropy=entropy.cpu().tolist(), top=top.cpu().tolist(),
                          different=(values != self.net.token.weight[symbols]).any(-1).cpu().tolist())
            state[valid.to(self.device)] = values
            if self.edit == "donor":
                emitted = torch.full_like(req.key, -1)
                emitted[valid] = symbols.cpu()
                donors = donor_map(req, valid.tolist(), emitted)
                record["donors"] = donors
                recv = [i for i, j in donors.items() if j >= 0]
                state[recv] = state[[donors[i] for i in recv]]
                # Impossible donors remain sham and are excluded from the donor contrast.
        self.traces.append(record)
        return out, state


def census(net, episodes, *, archived=None):
    """Return a private exhaustive census of the *actual* stopped calls."""
    live = Live(net, episodes)
    table_count = len(episodes[0])
    # Each query is independent. The synthetic marker program never reaches the model.
    import itertools
    fields = list(itertools.product(range(len(episodes)), range(table_count), range(2), range(2),
                                    range(2), range(12)))
    req = requests([(t, k, (0, 0), order) for t, _, order, _, _, k in fields])
    _, table, _, final, rel, key = torch.tensor(fields).unbind(-1)
    results, _ = live(req, torch.arange(len(req)), table, rel, key, final, None)
    tape = results.reshape(len(episodes), table_count, 2, 2, 2, 12, 2)
    if archived is not None:
        for j, prompt in enumerate(("30", "26")):
            expect = torch.tensor(archived[prompt][:len(episodes)])
            need(torch.equal(tape[:, 0, :, j], expect), "Online/census mismatch")
    return Census(tape), dict(reader=identity(net), tables=digest(episodes), batch=32,
                              digest=digest(tape.tolist()), calls=live.calls)
