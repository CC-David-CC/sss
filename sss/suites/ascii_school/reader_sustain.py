"""Equal exposure to two-call practice and long single-read rehearsal."""

from collections import Counter
from hashlib import sha256
from random import Random

from sss.records import digest
from .reader_compose import KEYS, Request, functions
from .reader_key_rank import require
from .reader_prevention import FIELD_PINS, source as short_source
from .reader_substeps import SEEDS, field
from .reader_substeps_field_switch import plan
from .reader_switch_early import SPLITS, START
from .structured_teaching import ASK, STOP

PLAN = "579e672bb33cf7aa870a23416d8a039d9a0e91f0a537057d6e2018d02049f3c0"
ARMS = ("sham", "target", "swap")
ANCHOR = dict(zip(ARMS, ("sham", "early", "swap_early"), strict=True))
OFFSETS = (0, 8, 16, 128, 512, 1536, 2944, 3072, 3073, 3080, 3088, 3104, 3200, 3584, 4608, 6144)
METRICS = ("b_returned", "true_a", "path", "strict", "AA", "AB", "BA", "BB",
           "AA_strict", "AB_strict", "BA_strict", "BB_strict")
JOINT = (("path", "BA"), ("strict", "BA_strict"))
WITHDRAW = 3072
CYCLE = 96
PREVENTION = {
    7612: "10fd12c7cc2d69cb7fd2162681a5224d3f63569cae1439381b98c6b9d1ed433a",
    7613: "2beffb7b4200d62c40e55ef01c492d03348b5b7326fb47c996b0c683f3d65336",
    7614: "2dc9a65588f110fdb32ebf4988a2050656614ebe98c7cb06f00718111942b79f",
}
# Composition draw order, target and swapped field batches, including labels.
STREAMS = {
    7612: (
        "78745935edc3c3c79c1f15951afffc7006cc9132762f6b65d4421e2821af26f1",
        "70080da45729a46d46b6c907cb7f1a84130d33725104a6a3f3d115c31269263f",
        "bbaf91c6d72df160b215cf0e23922b0fac27257e7e35b319a69256256b0fcb1f",
    ),
    7613: (
        "d6370ab2914da1f3755b72089cabb1e32f37f191e12a197a0e1bd66f70d686c1",
        "8b655b5ed3215d73ec7b853ed1f5988c9accf39a99d6863830dc0cb008fea117",
        "4c7a4ccde59ab40ffa661e57cebad11c784eb0bc8e24b86e405113dea181e33b",
    ),
    7614: (
        "f47149bb256d8b2a451126a66e3c47504305486d8a64e0a43b6985ec2abb0e9e",
        "55677addb1a348f1c676efcbd3a5e4c13e92272419890015456c08727abae544",
        "fc8ff510c220efffeb259bfaafdcb483d006f68699e186b2430d855ba8b0130e",
    ),
}


def assigned(seed, wave):
    require(seed in SEEDS and type(wave) is int and 0 <= wave < len(ARMS), "Invalid wave")
    return ARMS[(SEEDS.index(seed)+wave) % len(ARMS)]


def field_batches(seed, practice, mode):
    """Generate 32 full passes. A and B use separate tables at every step."""
    require(mode in ("target", "swap") and seed in SEEDS and len(practice) == 64,
            "Invalid field stream")
    anchor = Random(f"prevention-1/{seed}")
    order = anchor.sample(range(64), 64)
    values = anchor.sample(KEYS, len(KEYS))
    for cycle in range(WITHDRAW//CYCLE):
        rng = Random(f"sustain-1/{seed}/{cycle}")
        # Both boundary cycles use original rows. Exactly 16 use reordered rows.
        view = int(cycle == 1 or 2 <= cycle <= 30 and cycle % 2 == 0)
        tables = [practice[j][view] for j in order]
        inverse = [functions(table)[int(j < 32)] for j, table in enumerate(tables)]
        boundary = cycle in (0, 31)
        # The original window uses values[j] then values[j+32] modulo 12.
        shifts = [0, 8] if boundary else []
        choices = [n for n in KEYS if n not in shifts]
        shifts.extend(rng.sample(choices, len(choices)))
        batches = []
        for turn, shift in enumerate(shifts):
            positions = list(range(32))
            if not boundary or turn >= 2:
                rng.shuffle(positions)
            for start in range(0, 32, 4):
                group = []
                for pos in positions[start:start+4]:
                    code = values[(pos+shift) % len(KEYS)]
                    for op, j in ((1, pos), (0, pos+32)):
                        question = Request(tables[j], inverse[j].index(code), (op,))
                        key = bool(op) == (mode == "target")
                        group.append(field(question, 30 if key else ASK))
                batches.append(group)
        if cycle == 31:
            batches = batches[16:]+batches[:16]
        require(len(batches) == CYCLE and len({x for batch in batches for x, _ in batch}) == 768,
                "Repeated field question")
        counts = Counter(y for group in batches for _, y in group)
        require(len(counts) == 24 and set(counts.values()) == {32} and
                all(y[1] == STOP for y in counts), "Unbalanced field cycle")
        yield from batches


def source(root, seed, data):
    require(sha256((root.parents[1]/"SUBSTEPS-SUSTAIN.md").read_bytes()).hexdigest() == PLAN,
            "Changed long practice protocol")
    require(sha256((root/f"prevention-{seed}.json").read_bytes()).hexdigest() == PREVENTION[seed],
            "Different short anchor")
    pins, parent, child, cases, prefix, _ = short_source(root, seed, data)
    order = plan(seed, START)[START:START+OFFSETS[-1]]
    batches = [ids for task, ids in order if task == "C"]
    require(len(batches) == OFFSETS[-1] and batches[:len(prefix)] == prefix and
            all(len(ids) == 8 for ids in batches), "Wrong composition sequence")
    banks = {name: list(field_batches(seed, data["practice"], name)) for name in ("target", "swap")}
    for i, bank in enumerate(banks.values()):
        require(len(bank) == WITHDRAW and digest(bank[:16]) == digest(bank[-16:]) == FIELD_PINS[seed][i],
                "Changed practice anchor")
    for target, swap in zip(*banks.values(), strict=True):
        require(Counter(y for _, y in target) == Counter(y for _, y in swap)
                and all(x[:-1] == z[:-1] and x[-1] != z[-1]
                        for (x, _), (z, _) in zip(target, swap, strict=True)), "Unmatched prompts")
    pins.update(plan=PLAN, prevention=PREVENTION[seed], prefix=digest(order),
                fields={k: digest(v) for k, v in banks.items()}, examples=49152, tokens=4915200,
                field_examples=24576, field_tokens=2457600)
    require((pins["prefix"], pins["fields"]["target"], pins["fields"]["swap"]) == STREAMS[seed],
            "Unregistered practice stream")
    return pins, parent, child, cases, batches, banks
