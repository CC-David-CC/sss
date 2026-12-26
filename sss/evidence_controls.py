"""Matched whole-answer contrasts for either token or packet outputs."""

from collections import Counter


def score_groups(truth, replies, *, relevant, nuisance):
    """Score aligned families. Each pair indexes two variants within every family.

    Use complete canonical strings or bytes including the agreed stop marker.
    A missing reply is unavailable evidence. Encode an actual decoding failure
    explicitly, e.g. as the emitted token sequence without its stop.
    """
    truth, replies = list(truth), list(replies)
    if not truth or len(truth) != len(replies):
        raise ValueError("Incomplete family coverage")
    if not isinstance(truth[0], (list, tuple)):
        raise ValueError("Missing target family")
    width = len(truth[0])
    edges = {"relevant": tuple(relevant), "nuisance": tuple(nuisance)}
    seen = set()
    for group in edges.values():
        if not group:
            raise ValueError("Both intervention types are required")
        for i, j in group:
            if (type(i) is not int or type(j) is not int or not 0 <= i < width
                    or not 0 <= j < width or i == j or (min(i, j), max(i, j)) in seen):
                raise ValueError("Invalid or repeated pair")
            seen.add((min(i, j), max(i, j)))
    counts = {kind: dict(pairs=0, flips=0, both=0) for kind in edges}
    exact = complete = constant = 0
    histogram = Counter()
    for target, output in zip(truth, replies, strict=True):
        if (not isinstance(target, (list, tuple)) or not isinstance(output, (list, tuple))
                or len(target) != width or len(output) != width):
            raise ValueError("Incomplete variant coverage")
        for t, y in zip(target, output, strict=True):
            if type(t) not in (str, bytes) or not t or type(y) is not type(t):
                raise ValueError("Missing or incompatible answer")
        correct = [t == y for t, y in zip(target, output, strict=True)]
        exact += sum(correct)
        complete += all(correct)
        constant += len(set(output)) == 1
        histogram.update(output)
        for kind, pairs in edges.items():
            for i, j in pairs:
                if (target[i] != target[j]) != (kind == "relevant"):
                    raise ValueError("Intervention disagrees with the oracle")
                counts[kind]["pairs"] += 1
                counts[kind]["flips"] += output[i] != output[j]
                counts[kind]["both"] += correct[i] and correct[j]
    return dict(families=len(truth), complete=complete, constant=constant,
                total=width*len(truth), exact=exact, distinct=len(histogram),
                most_common=max(histogram.values()), **counts)
