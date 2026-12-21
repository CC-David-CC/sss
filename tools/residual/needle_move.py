"""Move identical target/distractor pairs through the same ASCII needle table."""

import json
import sys
from pathlib import Path

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.exercises import memory, one
from sss.suites.ascii_school.residual_report import require
from sss.suites.ascii_school.school import verify
from sss_integration.ascii_recurrent import new_model
from sss_integration.ascii_school_cuda import identity, load_checkpoint, materialize


def variants(count):
    for row in memory(512, count, "move-screen-v1"):
        if row["position"] != "early":
            continue
        prompt, answer = map(text, row["items"])
        header, *rows, pad, question = prompt.split("\n")
        target = question.split()[1][:-1]
        i = next(i for i, line in enumerate(rows) if line.startswith(target + "="))
        (j,) = [
            j
            for j, line in enumerate(rows)
            if sum(a != b for a, b in zip(target, line[:9], strict=True)) == 1
        ]
        block = [rows[i], rows[j]]
        other = [line for k, line in enumerate(rows) if k not in (i, j)]
        for name, pos in (
            ("early", 0),
            ("early_adjacent", 1),
            ("middle", len(other) // 2),
            ("middle_adjacent", len(other) // 2 + 1),
            ("late", len(other)),
            ("late_adjacent", len(other) - 1),
        ):
            p = "\n".join([header, *other[:pos], *block, *other[pos:], pad, question])
            require(len(p) == len(prompt), "Length drift")
            yield name, verify(one("needle", p, answer))


@torch.no_grad()
def measure(net, items):
    output = []
    for name in dict.fromkeys(key for key, _ in items):
        cases = [case for key, case in items if key == name]
        exact = first = 0
        prob = 0.0
        for start in range(0, len(cases), 4):
            batch = cases[start : start + 4]
            x, y = materialize(batch, "cpu")
            z = net(x)
            require(torch.isfinite(z).all(), "Invalid logits")
            j = batch[0][1].index(1) - 1
            require((y[:, j] != -100).all(), "Misaligned labels")
            if not start:
                torch.testing.assert_close(
                    z[:, j], net(x[:, : j + 1])[:, -1], atol=1e-4, rtol=1e-4
                )
            ok = z.argmax(-1) == y
            exact += int((ok | (y == -100)).all(1).sum())
            first += int(ok[:, j].sum())
            prob += float(z[:, j].double().softmax(-1).gather(1, y[:, j : j + 1]).sum())
        output.append(
            {
                "position": name,
                "n": len(cases),
                "exact": exact,
                "first": first,
                "probability": prob / len(cases),
            }
        )
    return output


if __name__ == "__main__":
    torch.set_num_threads(1)
    cases = list(variants(16))
    selection = sys.argv[2] if len(sys.argv) == 3 else "original"
    require(selection in ("original", "adjacent"), "Unknown group")
    require(len(cases) == 192, "Incomplete")
    cases = [
        (k, v) for k, v in cases if k.endswith("_adjacent") == (selection == "adjacent")
    ]
    docs = json.loads(Path("docs/residual/dense512/sources.json").read_bytes())
    for r in docs:
        path = Path(sys.argv[1]) / f"dense-{r['seed']}-512-v1" / "slot0.pt"
        require(file_sha256(path) == r["checkpoint"], "Checkpoint mismatch")
        net = new_model(0)
        net.load_state_dict(load_checkpoint(path)["weights"])
        net.eval()
        require(identity(net) == r["candidate"], "Identity mismatch")
        print(json.dumps({"seed": r["seed"], "rows": measure(net, cases)}), flush=True)
