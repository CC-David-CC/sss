"""Examples with information the final lookup cannot supply on its own."""

from collections import Counter
from dataclasses import dataclass
from random import Random

from sss.records import digest
from .reader_address import SEEDS, topology
from .reader_compose import KEYS, Request, functions, solve
from .reader_context_depth import END, schedule
from .reader_substeps import panels
from .structured_teaching import ASK, MASK, PAYLOAD, STOP

SCHEMA = "sss.reader-context-cues.v3"
ARMS = ("explicit", "latent")
GAP_ODDS = 4
WIDTH = 8
TABLES = 48
FAMILY = ("anchor", "answers", "keys")
EARLY = (0, 1, 3, 7)
DEPTHS = tuple(range(8))


def exposure(seed, arm):
    """Keep the original order. Each pair of complete epochs uses every table both ways."""
    if seed not in SEEDS or arm not in ARMS:
        raise ValueError("Unknown treatment")
    batches = schedule(seed, "grouped-open8")
    bits, hidden = [], Counter()
    rng = Random(f"sss-cue-epochs-v1/{seed}")
    for start in range(0, END, 768):
        chosen = set(rng.sample(range(64), 32))
        # Two consecutive 384-update epochs have complementary table assignments.
        for j, batch in enumerate(batches[start:start+768]):
            table = batch[0]//24
            if len(set(batch)) != WIDTH or any(i//12 != batch[0]//12 for i in batch):
                raise ValueError("Unmatched table or relation")
            drop = arm == "latent" and ((table in chosen) != (j >= 384))
            bits.append(drop)
            if drop:
                hidden.update(batch)
    if len(bits) != END or (arm == "latent" and hidden != Counter(dict.fromkeys(range(1536), 32))):
        raise ValueError("Unbalanced exposure")
    return bits


def prompt(request, hidden):
    x, second = request.inputs()
    if second is not None or len(x) != 99:
        raise ValueError("One read only")
    return (x[0], MASK, *x[2:]) if hidden else x


def answer(visible, value):
    """Find the relation by solving both alternatives for a displayed example."""
    if len(visible) != 99 or visible[-1] != ASK or visible[0] not in KEYS:
        raise ValueError("Incomplete example")
    rows = tuple(tuple(visible[j:j+4]) for j in range(2, 98, 4))
    maps = functions(rows)
    possible = {r for r in (0, 1) if visible[1] in (MASK, r+12)
                and solve(maps, visible[0], (r,)) == value}
    if len(possible) != 1:
        raise ValueError("Ambiguous or incorrect example")
    return possible.pop()


def oracle(prefix, target):
    """Use only serialized observations. An unanswered tie has no unique solution."""
    ops = {answer(x, y) for x, y in prefix}
    if (len(ops) > 1 or len(target) != 99 or target[-1] != ASK or
            target[0] not in KEYS or target[1] != MASK):
        raise ValueError("Inconsistent demonstrations or visible control")
    if not ops:
        return None
    rows = tuple(tuple(target[j:j+4]) for j in range(2, 98, 4))
    return solve(functions(rows), target[0], (ops.pop(),)), STOP


@dataclass(frozen=True)
class Triplet:
    goals: tuple
    demos: tuple

    def bank(self, depth, reverse=False):
        if type(depth) is not int or depth not in DEPTHS:
            raise ValueError("Unknown prefix")
        result = []
        for goal, demos in zip(self.goals, self.demos, strict=True):
            selected = demos[:depth]
            result.extend((*reversed(selected), goal) if reverse else (*selected, goal))
        return result

    def validate(self):
        u, v, w = self.goals
        labels = {r.answer() for r in self.goals}
        if (len({prompt(r, True) for r in self.goals}) != 1 or len(labels) != 2
                or v != w or u.ops == v.ops):
            raise ValueError("Not opposite outcomes for one identical target")
        a, b, c = self.demos
        if (len(a) != 7 or any(len({q.key for q in group}) != 7 or len(group) != 7
                              for group in (a, b, c))
                or [q.answer() for q in a] != [q.answer() for q in b]
                or [prompt(q, True) for q in a] != [prompt(q, True) for q in c]):
            raise ValueError("Broken prefix control")
        for goal, demo in zip(self.goals, self.demos, strict=True):
            if any(q.key == goal.key for q in demo):
                raise ValueError("Demonstration repeats the target key")
            if any(q.ops != goal.ops or q.answer() in labels for q in demo):
                raise ValueError("Example revealed an answer or changed the rule")
            for q in demo:
                if any(v in labels for k, _, _, v in q.table if k == q.key):
                    raise ValueError("Unused row at an example key revealed a target")
                if oracle([(prompt(q, True), q.answer())], prompt(goal, True)) != (goal.answer(), STOP):
                    raise ValueError("Example did not identify the rule")


def pairing_keys(maps, key, labels, anchor):
    """The original v2 screen determines only the fixed reciprocal table pairs."""
    return [k for k in KEYS if k != key and all(m[k]+PAYLOAD not in labels for m in maps)
            and maps[anchor][k] != maps[1-anchor][key]]


def partners(fresh):
    """Pair even and odd table indices in order, before assigning the anchor relation."""
    graphs = [functions(t) for t in fresh]

    def compatible(i, j):
        key = i % 12
        labels = {m[key]+PAYLOAD for m in graphs[i]}
        return all(len(pairing_keys(graphs[j], key, labels, a)) >= 7 for a in (0, 1))

    # Augment a bipartite matching. Each table is support for its own partner.
    edges = {i: [j for j in range(1, TABLES, 2) if compatible(i, j) and compatible(j, i)]
             for i in range(0, TABLES, 2)}
    paired = {}

    def assign(i, seen):
        for j in edges[i]:
            if j not in seen:
                seen.add(j)
                if j not in paired or assign(paired[j], seen):
                    paired[j] = i
                    return True
        return False

    for i in edges:
        if not assign(i, set()):
            raise ValueError("No complete pairing without target keys")
    return {**paired, **{i: j for j, i in paired.items()}}


def eligible(maps, key, labels, anchor):
    """A demonstration must be safe under either relation, even after mirroring."""
    safe = [k for k in KEYS if k != key and all(m[k]+PAYLOAD not in labels for m in maps)]
    allowed = {maps[1-anchor][k] for k in safe}
    return [k for k in safe if maps[anchor][k] in allowed]


def rename_partner(rows, support, i):
    """Keep the partner topology while excluding both possible answers symmetrically."""
    key = i % 12
    labels = {m[key]+PAYLOAD for m in functions(rows)}
    rng = Random(f"sss-cue-rename-v3/{i}")
    for _ in range(2048):
        names = rng.sample(KEYS, len(KEYS))
        alternate = tuple((names[s], op, names[d], PAYLOAD+names[v-PAYLOAD])
                          for s, op, d, v in support)
        maps = functions(alternate)
        if (all(m[key]+PAYLOAD not in labels for m in maps)
                and all(len(eligible(maps, key, labels, a)) >= 7 for a in (0, 1))):
            if topology(alternate) != topology(support):
                raise ValueError("Rename changed the partner graph")
            return alternate
    raise ValueError("No safe partner alphabet")


def triplet(rows, support, i):
    key, anchor = i % 12, (i//12) % 2
    goals = tuple(Request(rows, key, (r,)) for r in (anchor, 1-anchor, 1-anchor))
    labels = {q.answer() for q in goals}
    maps = functions(support)
    allowed = eligible(maps, key, labels, anchor)
    keys = Random(f"sss-cue-query-v1/{i}").sample(allowed, 7)
    mirror = [maps[1-anchor].index(maps[anchor][k]) for k in keys]
    demos = tuple(tuple(Request(support, k, q.ops) for k in indices)
                  for q, indices in zip(goals, (keys, mirror, keys), strict=True))
    return Triplet(goals, demos)


def bank():
    data = panels()
    fresh = [t for t, _ in data["fresh"]]
    families = {topology(t) for t in fresh}
    if (len(fresh) != TABLES or len(families) != TABLES or
            any(topology(t) in families for split in ("practice", "validation") for t, _ in data[split])):
        raise ValueError("Leaking table families")
    plans = {name: [] for name in ("same", "other")}
    paired = partners(fresh)
    for i, rows in enumerate(fresh):
        alternate = rename_partner(rows, fresh[paired[i]], i)
        # Other tables share the fresh split. Use a separate row rotation.
        for name, source in (("same", rows), ("other", alternate[1:]+alternate[:1])):
            case = triplet(rows, source, i)
            case.validate()
            plans[name].append(case)
    return plans


def design(seed, arm, masks, plans):
    return dict(arm=arm, gap_odds=GAP_ODDS, masks=digest(masks), hidden_packs=sum(masks),
                trials=digest({k: [[(prompt(r, True), r.answer()) for r in c.bank(7)]
                                   for c in cases] for k, cases in plans.items()}),
                seed=seed)


def budget(steps, packed=True):
    """Dense score entries and matrix multiply estimates. One multiply-add counts twice."""
    if type(steps) is not int or not 0 <= steps <= END or type(packed) is not bool:
        raise ValueError("Unknown budget")
    positions = steps*WIDTH*100
    length = 800 if packed else 100
    scores = positions*length*8*8
    block = 8*positions*(4*512**2+3*512*1792)
    heads = steps*WIDTH*4*(2*512*32+24*512*3)
    attention = 2*64*scores
    return dict(requests=steps*WIDTH, positions=positions, score_entries=scores,
                forward_matmul_flop=2*(block+heads+attention))
