"""Replay controlled episodes using a discrete census or online frozen reader."""

from collections import Counter
from itertools import islice
from time import monotonic

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import solve_path
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.grading import grade, groups
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .controller import execute, requests
from .online import Live


def swap_check(episodes, batch, tape, state, edit):
    """Judge against a separate counterfactual. Never alter the reference target."""
    totals = Counter()
    if edit not in ("donor", "shift") or not state:
        return {}
    donors = state[0]["donors"]
    for i, (t, start, ops, order) in enumerate(batch):
        need(len(ops) == 2, "Only two-step interventions registered")
        if tape[i][0][9] != 1 or tape[i][0][4] or len(tape[i]) < 2:
            totals["no_bridge"] += 1
            continue
        actual = tape[i][0][6]
        if edit == "donor":
            donor = donors.get(i, -1)
            if donor < 0:
                totals["missing_donor"] += 1
                continue
            dt, dk, do, du = batch[donor]
            arm = tape[donor][0]
            need((t, ops, order) == (dt, do, du) and dk != start and arm[9] and not arm[4]
                 and arm[6] != actual, "Wrong donor pool")
            key = arm[6]
        else:
            key = (actual+1) % 12
        # Evaluate the requested second instruction on the actual donor symbol.
        fn = episodes[t][ops[1]//2][order]
        answer, = [v for k, r, _, v in fn if k == key and r == 12+ops[1] % 2]
        gold = solve_path(episodes[t], start, ops)[-1]+PAYLOAD
        if gold == answer:
            totals["collision"] += 1
            continue
        last = tape[i][1]
        if not last[8] or last[3] != 1 or not last[4]:
            totals["unused"] += 1
            continue
        totals["eligible"] += 1
        totals["responded"] += tuple(last[6:8]) == (answer, STOP)
        totals["original"] += tuple(last[6:8]) == (gold, STOP)
    need(sum(v for k, v in totals.items() if k not in ("responded", "original")) == len(batch),
         "Pair mismatch")
    return dict(totals)


@torch.inference_mode()
def evaluate(model, reader, episodes, arm, *, depth=False, length=2, assist=False, token_shift=False,
             chunk=192, check=None, observer=None):
    """Every execution begins with empty state. A chunk never spans two policy variants."""
    online = isinstance(reader, Live)
    need(not assist or model is None, "A learned policy cannot receive gold keys")
    need(not token_shift or not online or reader.mode == "plain", "Double intervention")
    need(chunk % 12 == 0 and (not online or reader.edit != "donor" or not depth), "Unequal donor pool")
    if model is not None:
        model.eval()
    counter = "calls" if online else "lookups"
    before = getattr(reader, counter)
    start, elapsed = monotonic(), 0.
    descriptors = []
    traces, observations, changes = [], [], Counter()
    it = groups(episodes, length, depth=depth)
    while subset := list(islice(it, chunk)):
        if check:
            check()
        raw = [v for _, g in subset for v in g]
        req = requests(raw)
        labels = (torch.tensor([solve_path(episodes[t], k, seq) for t, k, seq, _ in raw])
                  if assist else None)
        if online:
            reader.reset()
        tick = monotonic()
        attention = [] if observer is not None else None
        result, _ = execute(model, req, reader, trace=True, oracle=labels, attention=attention,
                            intervention="shift" if token_shift else "unchanged")
        if online and reader.device.type == "cuda":
            torch.cuda.synchronize(reader.device)
        elapsed += monotonic()-tick
        if observer is not None:
            observer.record(req, attention, result)
        items = result.tolist()
        descriptors.extend(subset)
        traces.extend(items)
        if online:
            changes.update(swap_check(episodes, raw, items, reader.traces, reader.edit))
            observations.append(reader.traces)
    rows, flags, _ = grade(episodes, descriptors, traces, arm)
    calls = getattr(reader, counter)-before
    need(rows["all"]["calls"] == calls, "Call accounting mismatch")
    raw = [[*k, flags[k]] for k, _ in descriptors]
    # Length-independent private representation includes actual calls only.
    live = [[row for row in sequence if row[0]] for sequence in traces]
    result = dict(scores=rows, groups=raw, ids=digest([k for k, _ in descriptors]),
                  events=live, decisions=digest(live), transport=observations,
                  counterfactual=dict(changes), assisted=assist, shifted=token_shift,
                  cost=dict(elapsed_s=monotonic()-start, execution_s=elapsed, calls=calls,
                            method="online" if online else "offline_join"))
    if online:
        values = [v for batch in observations for stamp in batch for v in stamp["entropy"]]
        result.update(channel=reader.mode, intervention=reader.edit,
                      width=reader.net.token.embedding_dim, dtype=str(reader.net.token.weight.dtype),
                      vector_bytes=reader.net.token.weight.element_size()*reader.net.token.embedding_dim,
                      symbol_bytes=8, valid_bridges=len(values),
                      different=sum(v for batch in observations for stamp in batch for v in stamp["different"]),
                      entropy_nats=(sum(values)/len(values) if values else None))
    return result


def require_equal(a, b):
    for name in ("scores", "groups", "ids", "events", "decisions"):
        need(a[name] == b[name], "Replay disagreement in "+name)
    need(a["cost"]["calls"] == b["cost"]["calls"], "Replay calls changed")
