"""Paired exact-prefix diagnostics and live greedy retrieval. No generation during fitting."""

from collections import Counter
from dataclasses import replace

import torch

from sss.records import digest
from sss.suites.episodic_memory.algebra import LIMIT, Memory, parse
from sss.suites.episodic_memory.game import demonstrate, lessons
from sss.suites.episodic_memory.lexicon import IDS, LABEL, PAD, commands, observe, packed, prompt, units
from sss.suites.episodic_memory.worlds import world
from .story_dialogue import amp

PANELS = ("atomic", "wording", "schema", "composition", "combined")
CALL, EXECUTE, ANSWER, STOP = (IDS[k] for k in ("<call>", "<execute>", "<answer>", "<stop>"))


def panels(n=8):
    groups = {}
    for name in PANELS:
        groups[name] = [(w, t) for i in range(n) for w in [world(name, i)] for t in lessons(w)]
    groups["practice"] = [(w, t) for i in range(n) for w in [world("practice", i)] for t in lessons(w)]
    return groups


def interventions(group):
    """Hold each current-port question fixed. Change its answer, then an unrelated fact."""
    cases = []
    for w, t in group:
        if t.task.skill != "current":
            continue
        row = max((r for r in w.rows if r.session == t.task.arg and r.kind == "set"), key=lambda r: r.time)
        noise = next(r for r in w.rows if r.session != t.task.arg and r.kind == "set")
        trio = [t]
        for changed in (row, noise):
            value = str(8000+(int(changed.content.split()[-1])-7999) % 16)
            edited = changed._replace(content=changed.content.rsplit(" ", 1)[0]+" "+value)
            twin = replace(w, rows=tuple(edited if r == changed else r for r in w.rows))
            with Memory(twin) as db:
                trio.append(demonstrate(twin, t.task, db))
        if trio[1].answer == t.answer or trio[2].answer != t.answer:
            raise ValueError("Invalid edit")
        cases.extend(trio)
    return cases


def padded(rows, device):
    size = max(map(len, rows))
    return torch.tensor([v+[PAD]*(size-len(v)) for v in rows], dtype=torch.long, device=device)


def targets(batch):
    return batch[:, :-1] % LABEL, batch[:, 1:]-LABEL


@torch.inference_mode()
def flags(net, rows, device):
    """If all greedy decisions on the causal reference prefix match, execution follows it."""
    marks = []
    for start in range(0, len(rows), 8):
        batch = padded(rows[start:start+8], device)
        x, y = targets(batch)
        with amp(device):
            logits = net(x)
        if not torch.isfinite(logits).all():
            raise ValueError("Nonfinite logits")
        hit = logits.argmax(-1) == y
        policy = y >= 0
        final = (y == ANSWER).int().cumsum(1).bool()
        first = ((y == EXECUTE).int().cumsum(1)-(y == EXECUTE).int()) == 0
        good = hit | ~policy
        marks.append(torch.stack([good.all(1), (good | final).all(1), (good | ~final).all(1),
                                  (good | ~first | final).all(1)], dim=1))
        del logits
    return torch.cat(marks).cpu().tolist()


def compiled(groups, mode):
    result = {k: [packed(t, mode) for _, t in v] for k, v in groups.items()}
    atomic = groups["atomic"]
    result["blind"] = [packed(t, mode, "blind") for _, t in atomic]
    result["port_edits"] = [packed(t, mode) for t in interventions(atomic)]
    return result


def counts(scores, cases):
    keys = ("exact", "actions", "given_results", "first")
    query = [x for x, (_, r) in zip(scores, cases, strict=True) if r.steps]
    by_skill = {}
    for (passed, *_), (_, t) in zip(scores, cases, strict=True):
        row = by_skill.setdefault(t.task.skill, [0, 0])
        row[0] += int(passed)
        row[1] += 1
    return dict(n=len(scores), requests=len(query), skills=by_skill, **{
        k: sum(x[i] for x in (query if k in ("actions", "first") else scores))
        for i, k in enumerate(keys)})


def readings(net, groups, banks, device):
    net.eval()
    scores = {}
    for name, rows in banks.items():
        checks = flags(net, rows, device)
        if name == "port_edits":
            scores[name] = dict(n=len(checks)//3, all_three=sum(
                all(x[0] for x in checks[i:i+3]) for i in range(0, len(checks), 3)))
        else:
            scores[name] = counts(checks, groups["atomic" if name == "blind" else name])
    return scores


class Session:
    """State for one independent model conversation. No target is passed to advance."""

    def __init__(self, w, task, mode):
        self.memory = Memory(w)
        self.mode = mode
        self.book = commands(w.schema, mode)
        self.context = prompt(task)
        self.pending = []
        self.actions = []
        self.generated = 0
        self.errors = 0
        self.answer = None
        self.done = False

    def advance(self, word):
        self.generated += 1
        self.context.append(word)
        self.pending.append(word)
        if word == STOP:
            if self.pending[0] == ANSWER:
                self.answer = tuple(self.pending[1:-1])
            else:
                self.errors += 1
            self.done = True
        elif word == EXECUTE:
            if self.memory.calls >= LIMIT:
                self.errors += 1
                self.done = True
                return
            text = self.book.get(tuple(self.pending[1:-1])) if self.pending[0] == CALL else None
            try:
                result = self.memory.ask(text, self.mode)
                self.actions.append(parse(text, self.mode, self.memory.schema))
            except ValueError:
                self.errors += 1
                result = "invalid"
            self.context.extend(observe(result))
            self.pending.clear()
        if self.generated >= 100 or len(self.context) >= 250:
            self.done = True

    def grade(self, ref):
        correct = self.answer == units(ref.answer)
        exact = correct and not self.errors and self.actions == [a for a, _ in ref.steps]
        return dict(correct=int(correct), exact=int(exact), queries=self.memory.calls,
                    invalid=int(self.errors > 0), stopped=int(self.answer is not None), tokens=self.generated,
                    premature=int(self.answer is not None and self.memory.calls < len(ref.steps)),
                    extra=max(0, self.memory.calls-len(ref.steps)))


@torch.inference_mode()
def live(net, items, mode, device, width=8):
    """Run the policy without target prefixes. Dynamic padding is always on the right."""
    net.eval()
    result = Counter()
    for begin in range(0, len(items), width):
        group = items[begin:begin+width]
        runs = [Session(w, t.task, mode) for w, t in group]
        try:
            while active := [s for s in runs if not s.done]:
                x = padded([s.context for s in active], device)
                end = torch.tensor([len(s.context)-1 for s in active], device=device)
                with amp(device):
                    logits = net(x)[torch.arange(len(active), device=device), end]
                if not torch.isfinite(logits).all():
                    raise ValueError("Nonfinite policy")
                for s, k in zip(active, logits.argmax(1).tolist(), strict=True):
                    s.advance(k)
            for s, (_, t) in zip(runs, group, strict=True):
                result.update(s.grade(t))
        finally:
            for s in runs:
                s.memory.__exit__(None, None, None)
    return dict(result, n=len(items))


def fingerprint(groups):
    return digest({k: [(w.identity, r.task.skill, r.task.prompt, r.steps, r.answer) for w, r in v]
                   for k, v in groups.items()})
