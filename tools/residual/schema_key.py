"""Offline causal argmax diagnostic. Restrict only the declared argument key."""

from sss.suites.ascii_school.chat import BOS, CALL, EOM, LOOK, TOOLS, WEATHER, compact

OPEN = bytes([CALL]) + b'{"arguments":{"'
PREFIXES = {
    bytes([BOS, TOOLS]) + compact([tool]).encode("ascii") + bytes([EOM]): key
    for tool, key in ((LOOK, b"label"), (WEATHER, b"city"))
}


def choose(prefix, raw):
    """Uses only tokens already emitted and the next unconstrained choice."""
    pos = prefix.rfind(OPEN)
    if pos < 0:
        return raw
    emitted = prefix[pos + len(OPEN) :]
    for declaration, key in PREFIXES.items():
        if (
            prefix.startswith(declaration)
            and len(emitted) < len(key)
            and key.startswith(emitted)
        ):
            return key[len(emitted)]
    return raw


def exact(pair, predictions, rule=choose):
    # Stop at the first mismatch. Every prefix inspected so far is reachable.
    ids, mask = pair
    changed = False
    for i, learned in enumerate(mask):
        if learned:
            raw = predictions[i - 1]
            selected = rule(bytes(ids[:i]), raw)
            changed |= raw != selected
            if selected != ids[i]:
                return "failed"
    return "rescued" if changed else "unchanged"


def opening(prefix, raw):
    """After CALL, emit only the fixed JSON opening up to the value string."""
    pos = prefix.rfind(bytes([CALL]))
    if pos >= 0:
        emitted = prefix[pos:]
        for declaration, key in PREFIXES.items():
            fixed = OPEN + key + b'":"'
            if (
                prefix.startswith(declaration)
                and len(emitted) < len(fixed)
                and fixed.startswith(emitted)
            ):
                return fixed[len(emitted)]
    return raw
