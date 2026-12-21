"""Position controls for dev tables and the first divergent greedy token."""

import torch

from sss.records import digest
from sss.suites.ascii_school.chat import END_TURN, EOM
from sss.suites.ascii_school.displacement import responses, tables
from sss.suites.ascii_school.residual_report import require

from .ascii_recurrent import budget, repeated
from .ascii_same_table import metrics, oracle
from .ascii_school_cuda import materialize


def move_question(pair):
    data, mask = pair
    start = mask.index(1)
    first = data.index(b"Read the value next to ")
    question, table = data[first : start - 2].split(b"\n", 1)
    require(
        question.endswith(b"Give it exactly.") and len(table.splitlines()) == 6,
        "Expected six-row control",
    )
    changed = data[:first] + table + b"\n" + question + data[start - 2 :]
    require(
        len(changed) == len(data) and changed[start:] == data[start:],
        "Broken alignment",
    )
    return changed, mask


def split_errors(logits, truth):
    """Only classify the first failure. Later teacher-forced outputs are ignored."""
    require(
        logits.shape == (6, 7, 128) and truth.shape == (6, 7), "Unexpected supervision"
    )
    pred = logits.argmax(-1)
    ok = pred == truth
    require(all(int(x) in (END_TURN, EOM) for x in truth[:, -1]), "Missing delimiter")
    outcome = []
    for q, row in enumerate(ok.tolist()):
        if all(row):
            outcome.append("complete")
        else:
            first = row.index(False)
            token = int(pred[q, first])
            if token in (END_TURN, EOM):
                outcome.append("stop" + str(first))
            elif first == 6:
                outcome.append("delimiter")
            else:
                outcome.append("char" + str(first))
    return outcome


@torch.no_grad()
def measure_position(net):
    records = []
    for i, width, offset, base in tables():
        if width != 6 or offset:
            continue
        if i % 8 == 0:
            budget()
        panel = oracle(base)
        for location, group in (
            ("before", base),
            ("after", list(map(move_question, base))),
        ):
            j = group[0][1].index(1) - 1
            x, y = materialize(group, "cpu")
            y = y[:, j : j + 7]
            out = repeated(net, x, 1, 1)[:, j : j + 7]
            require(torch.isfinite(out).all(), "Nonfinite logits")
            if i % 8 == 0:
                prefix = repeated(net, x[:, : j + 1], 1, 1)[:, -1]
                torch.testing.assert_close(prefix, out[:, 0], rtol=1e-4, atol=1e-4)
                require(
                    torch.equal(prefix.argmax(1), out[:, 0].argmax(1)),
                    "Prefix mismatch",
                )
            failures = split_errors(out, y)
            ok = torch.tensor([k == "complete" for k in failures])
            truth = y[:, 0]
            p = out[:, 0].double().softmax(-1)
            chosen = responses(p.argmax(1).tolist(), truth.tolist(), 0)
            records.append(
                {
                    "panel": panel,
                    "index": i,
                    "location": location,
                    "chosen": chosen,
                    "failures": failures,
                    "prefix_length": j + 1,
                    "prompts": digest([d[: j + 1].hex() for d, _ in group]),
                    **metrics(p, truth, ok),
                }
            )
    return records
