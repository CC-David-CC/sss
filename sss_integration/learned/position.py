"""Frozen binary E2 policy interventions. No reader, optimizer or calls."""

from collections import Counter
from itertools import product
from math import sqrt

import torch

from sss.suites.ascii_school.learned.diagnose import need, program
from ..dnpa_probe import identity
from .controller import Policy


# None uses learned attention. A 0 or 1 selects that logical slot.
MODES = {
    "native": (None, None),
    "first": (0, None),
    "second": (None, 1),
    "both": (0, 1),
    "reverse": (1, 0),
    "equal": ("mean", "mean"),
}
ORDERS = tuple(product((0, 1), repeat=2))
KEYS = 12


def _apply(policy, memory, key, status, state, select):
    bank, addresses, valid = memory
    need(bank.shape[1:] == (2, 32) and valid.all(), "Expected two occupied slots")
    scores = torch.einsum("bd,bld->bl", policy.query(state), addresses) / sqrt(addresses.size(-1))
    learned = scores.softmax(-1)
    if select is None:
        weight = learned
    elif select == "mean":
        weight = torch.full_like(learned, .5)
    else:
        need(select in (0, 1), "Unknown slot")
        weight = torch.zeros_like(learned)
        weight[:, select] = 1.
    context = torch.einsum("bl,bld->bd", weight, bank)
    inputs = torch.cat((context, policy.key(key), status.float()[:, None]), -1)
    updated = policy.cell(inputs, state)
    logits = policy.head(torch.cat((updated, context), -1)).reshape(-1, 4, 2)
    need(all(torch.isfinite(t).all() for t in (logits, updated, learned)), "Nonfinite policy")
    if select is None:
        # Against the real model and an equivalent change in memory layout.
        for ref in (memory, tuple(t.flip(1) for t in memory)):
            ref_logits, ref_state = policy(ref, key, status, state)
            torch.testing.assert_close(logits, ref_logits, atol=1e-6, rtol=1e-6)
            torch.testing.assert_close(updated, ref_state, atol=1e-6, rtol=1e-6)
            need(torch.equal(logits.argmax(-1), ref_logits.argmax(-1)), "Decision drift")
    return logits, updated, weight


def _passes(policy, ops, key, mode):
    """Second pass always conditions on a usable symbol. Never a reader call."""
    memory = policy.memory(ops)
    state = torch.zeros(len(key), 64)
    logits, weights = [], []
    for j, edit in enumerate(MODES[mode]):
        field, state, w = _apply(policy, memory, key, torch.full_like(key, j), state, edit)
        logits.append(field)
        weights.append(w[:, j])
    return torch.stack(logits, 1), torch.stack(weights, 1)


def _stats(score, weight, ops):
    """One record per distinct starting key. Every mock second turn remains conditional."""
    predicted = score.argmax(-1)
    table, rel, source, final = predicted.unbind(-1)
    clock = torch.tensor([0, 1]).expand_as(ops)
    correct = torch.stack((table == 0, rel == ops, source == clock, final == clock), -1)
    eligible = correct[:, 0, (0, 2, 3)].all(1)
    paired = correct.flatten(1).all(1)
    margins = (score[:, :, 1, 1] - score[:, :, 1, 0]) * (2*ops-1)
    return dict(
        n=len(ops), eligible=int(eligible.sum()), hypothetical=int((~eligible).sum()),
        fields=correct.sum(0).tolist(), relations=dict(sorted(Counter(map(program, rel.tolist())).items())),
        both_relations=int((rel == ops).all(1).sum()), both=int(paired.sum()),
        slot_mass=weight.double().mean(0).tolist(),
        margin=margins.double().mean(0).tolist(),
        min_margin=margins.min(0).values.tolist(),
        ties=(score[:, :, :, 1] == score[:, :, :, 0]).sum(0).tolist(),
    ), paired


def _contrast(predicted, index):
    """Pairs differing only in the indexed instruction, matched by key and other symbol."""
    pairs = (("AA", "BA"), ("AB", "BB")) if index == 0 else (("AA", "AB"), ("BA", "BB"))
    both_right = changed = 0
    for left, right in pairs:
        a = predicted[left][:, index]
        b = predicted[right][:, index]
        changed += int((a != b).sum())
        both_right += int(((a == 0) & (b == 1)).sum())
    return dict(pairs=2*KEYS, changed=changed, correct=both_right)


@torch.inference_mode()
def inspect_policy(policy):
    need(type(policy) is Policy and not any(m.training for m in policy.modules()), "Require evaluated Policy")
    need(all(t.device.type == "cpu" and t.dtype == torch.float32 and torch.isfinite(t).all()
             for t in policy.state_dict().values()), "Require finite CPU FP32 policy")
    need(torch.equal(policy.positions, torch.eye(8)), "Changed position tags")
    before = identity(policy)
    ops = torch.tensor([op for op in ORDERS for k in range(KEYS)])
    key = torch.arange(KEYS).repeat(len(ORDERS))
    baseline, rows = {}, {}
    for mode in MODES:
        logits, weights = _passes(policy, ops, key, mode)
        if mode == "equal":
            # Swapping the two symbols changes neither mean symbol nor mean position.
            torch.testing.assert_close(logits[KEYS:2*KEYS], logits[2*KEYS:3*KEYS], rtol=0, atol=0)
        outcomes, predicted = {}, {}
        for i, op in enumerate(ORDERS):
            take = slice(i*KEYS, (i+1)*KEYS)
            name = program(op)
            record, paired = _stats(logits[take], weights[take], ops[take])
            if mode == "native":
                baseline[name] = paired
            old = baseline[name]
            record.update(kept=int((paired & old).sum()), gained=int((paired & ~old).sum()),
                          lost=int((~paired & old).sum()))
            outcomes[name] = record
            predicted[name] = logits[take].argmax(-1)[:, :, 1]
        rows[mode] = dict(orders=outcomes, edits=[_contrast(predicted, j) for j in (0, 1)])
    need(identity(policy) == before, "Policy mutation")
    return dict(model=before, modes=rows)
