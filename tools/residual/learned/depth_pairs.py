"""Match the same paths across depth readings, channels and curricula."""

from sss.records import digest
from sss.suites.ascii_school.learned.comparisons import compare, interaction, select
from sss.suites.ascii_school.learned.curriculum import READINGS, depth_requests, feasible, program
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.grading import METRICS

READ = READINGS[-2:]
CHANNELS = ("token", "latent")


def audit_paths(row, length, channel, *, oracle=False, tables=12):
    """Check depth panels separately from the sixteen-program, two-call bank."""
    need(channel in ("plain", *CHANNELS) and (not oracle or channel == "plain")
         and row["assisted"] is oracle and row["channel"] == channel and not row["shifted"]
         and row["intervention"] == "unchanged" and row["cost"]["method"] == "online",
         "Expected unmodified depth channel")
    rows = [(t, k, program(seq), name) for t, k, seq, name in depth_requests(length, tables)]
    need(rows and list(row.members) == rows and row["ids"] == digest(rows),
         "Different sampled length, program or table")
    names = ("all", *sorted(feasible(length)))
    for name in names:
        group = select(row.members, name)
        info = row["scores"][name]
        n = len(group)
        need(info["groups"] == n and n > 0 and all(
            info[k] == sum(v[k] for v in group.values()) for k in METRICS), "Mismatched path counts")
        need(info["original"] + info["accidental"] == info["endpoint"]
             and info["strict"] <= info["original"] <= info["endpoint"] <= n,
             "Confused a stopped endpoint with a complete path")
        need(sum(v for k, v in info.items() if k.startswith("stop_")) == n
             and 0 <= info["calls"] <= 6*n*length, "Missing stop or inconsistent call count")
        remaining = n
        reasons = {k: v for k, v in info.items() if k.startswith("first_")}
        need(all(type(v) is int and v >= 0 for v in reasons.values()), "Invalid first failure")
        for i in range(1, length+1):
            remaining -= sum(v for k, v in reasons.items() if k.startswith(f"first_{i}_"))
            need(remaining == info[f"survived_{i}"], "First failure and hop survival disagree")
        need(remaining == info["original"] == n-sum(reasons.values()), "Wrong terminal survival")
    need(row["scores"]["all"]["calls"] == row["cost"]["calls"], "Missing reader cost")
    return names


def matched_depth(data, *, tables=12):
    """No deletion of difficult paths. A missing reading cannot create a comparison."""
    by_length = {}
    for length in (2, 3, 4, 8):
        reference = data.get(("balanced", READ[-1], "depth-reference", length))
        if reference is None:
            continue
        for key in ("plain", "oracle"):
            names = audit_paths(reference[key], length, "plain", oracle=key == "oracle", tables=tables)
        result = dict(readings=list(READ), retention={}, packet_minus_token={})
        pairs = {}
        for arm in ("balanced", "curriculum"):
            stages = [data.get((arm, step, "depth", length)) for step in READ]
            if any(v is None for v in stages):
                continue
            pairs[arm] = {}
            group = result["retention"][arm] = {}
            for channel in CHANNELS:
                rows = [s[channel] for s in stages]
                for row in rows:
                    audit_paths(row, length, channel, tables=tables)
                pairs[arm][channel] = rows
                group[channel] = compare(*rows, names)
            result["packet_minus_token"][arm] = interaction(
                *pairs[arm]["token"], *pairs[arm]["latent"], names)
        if len(pairs) == 2:
            result["trained_minus_zero_shot"] = {
                k: interaction(*pairs["balanced"][k], *pairs["curriculum"][k], names) for k in CHANNELS}
        if pairs:
            by_length[str(length)] = result
    return by_length
