"""A separate, frozen E3 development readout using query edits on recorded tables."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from dataclasses import dataclass, replace
from itertools import product

import torch

from sss.records import digest
from sss.suites.ascii_school.learned import key_choice as kc
from sss.suites.ascii_school.learned.curriculum import bank
from sss.suites.ascii_school.learned.diagnose import need, graph_valid
from sss.suites.ascii_school.reader_substeps import FIELDS
from sss.suites.ascii_school.structured_teaching import MASK, PAYLOAD, STOP

from .conditional import (ARMS, ENDPOINTS, LAYOUTS, SEEDS, change, configure, features, identity,
                          number, restore, settings, summarize)

PARENT = "31d286fcca479e412b1b71853c95e19e6a0ce98a1e779cfef4ebdac6565076e8"
MODEL = "d352952d7b1aee318aa60cdd768ac07152f45dd54d089999d2a96dc9c0cc9f87"
CENSUS = "d4d71b71d32800250f2e5866233436fc3b33b33612a8a7943230b4c728515534"
VIEWS = ("base", "switch_query", "stay_query", "reverse", "display", "order", "source")
TOKENIZER = dict(keys=list(range(12)), relations=[12, 13], payload=PAYLOAD, prompts=list(FIELDS),
                 stop=STOP, mask=MASK, length=99, fields=["value", "destination", "next_key"])


def verify(payload):
    """Verify all recorded panels by digest. Expose only the fresh two-table panel."""
    checks = payload["controls"]
    need(checks["passed"] is True and checks["reader"] == MODEL, "Bad prior supplied control")
    panels = payload["panels"]
    need(set(panels) == {"practice", "validation", "fresh"}, "Wrong prior panels")
    pins = {}
    for split, data in panels.items():
        record = data["reader"]
        calls = 64 if split == "practice" else 12
        need(record["reader"] == MODEL and data["split"] == split and data["parent"] == PARENT
             and data["tokenizer"] == digest(TOKENIZER) and record["batch"] == 32
             and record["calls"] == calls * 192 and record["digest"] == digest(data["tape"]),
             "Wrong reader, prompts or responses")
        pins[split] = (record["tables"], record["digest"])
    need(digest(pins) == CENSUS, "Unrecognized recording")
    tables = bank("fresh")
    need(digest(tables) == pins["fresh"][0] and len(tables) == 12, "Mismatched requests")
    tokens = torch.tensor(panels["fresh"]["tape"])
    need(tokens.shape == (12, 2, 2, 2, 2, 12, 2) and tokens.dtype == torch.long, "Bad census")
    return tables, tokens


def queries(pair, side):
    """Stay within recorded tables. Replace payload edits with inverse first queries."""
    (rows, _), _ = pair
    maps = kc.functions(rows)
    for args in product(kc.KEYS, (0, 1), (0, 1), (0, 1)):
        edited = kc.contrasts((*pair, side), *args)
        base = edited["base"]
        yield base
        for name in ("switch", "stay"):
            target = edited[name].target()
            start = maps[base.first].index(target[0])
            case = replace(base, start=start)
            need(start != base.start and target == case.target(), "Invalid query contrast")
            yield case
        for name in ("reverse", "display", "order", "source"):
            yield edited[name]


@dataclass(frozen=True)
class Replay:
    # The lookup coordinates, responses and grading labels stay outside the selector.
    tape: torch.Tensor
    table: torch.Tensor
    order: torch.Tensor
    first: torch.Tensor
    start: torch.Tensor
    target: torch.Tensor
    rules: tuple

    @classmethod
    def build(cls, payload):
        tables, tape = verify(payload)
        seen = {graph_valid(pair[0]) for split in kc.SPLITS
                for a, b, _ in kc.episodes(split) for pair in (a, b)}
        prior = {kc.orbit(s) for split in kc.SPLITS for _, _, s in kc.episodes(split)}
        sides = kc._partitions()[len(prior):len(prior)+len(tables)]
        need(len(sides) == 12 and len({kc.orbit(x) for x in sides} - prior) == 12, "Rule overlap")
        tags, orders, first, starts, targets, rules = [], [], [], [], [], []
        for i, (pair, side) in enumerate(zip(tables, sides, strict=True)):
            for rows, _ in pair:
                pin = graph_valid(rows)
                need(pin not in seen, "Reused topology")
                seen.add(pin)
            for j, case in enumerate(queries(pair, side)):
                order = int(VIEWS[j % len(VIEWS)] == "order")
                need((case.first_rows, case.second_rows) == (pair[0][order], pair[1][order]),
                     "Unrecorded table or row order")
                tags.append(i)
                orders.append(order)
                first.append(case.first)
                starts.append(case.start)
                targets.append(case.target())
                rules.append(case.rule)
        need(len(rules) == 12 * 96 * len(VIEWS), "Wrong panel size")
        return cls(tape, *map(torch.tensor, (tags, orders, first, starts, targets)), tuple(rules))

    @torch.no_grad()
    def run(self, selector=None, channel="real"):
        """Use the real first output. A broken first read cannot trigger the second."""
        need(channel in ("real", "denied", "shifted") and (selector is not None or channel == "real"),
             "Unknown replay mode")
        n = len(self.rules)
        response = self.tape[self.table, 0, self.order, 0, self.first, self.start]
        key, stop = response.unbind(1)
        ok = (key >= 0) & (key < 12) & (stop == STOP)
        ids, = ok.nonzero(as_tuple=True)
        chosen = torch.full_like(key, -1)
        answer = torch.full_like(key, -1)
        if len(ids):
            inputs = [(self.rules[i], int(key[i])) for i in ids.tolist()]
            if selector is None:
                chosen[ids] = torch.tensor([r.action(k) for r, k in inputs])
            else:
                selector.eval()
                x = torch.tensor([features(r, k, channel) for r, k in inputs], dtype=torch.float32)
                logits, _ = selector(x)
                need(logits.shape == (len(ids), 2) and torch.isfinite(logits).all(), "Bad action head")
                chosen[ids] = kc.C + logits.argmax(1)
            result = self.tape[self.table[ids], 1, self.order[ids], 1, chosen[ids]-kc.C, key[ids]]
            values, last = result.unbind(1)
            valid = (last == STOP) & (values >= PAYLOAD) & (values < PAYLOAD + 12)
            answer[ids[valid]] = values[valid]
        correct = answer == self.target[:, 2]
        right_key = ok & (key == self.target[:, 0])
        route = chosen == self.target[:, 1]
        paths = right_key & route & correct
        report = summarize(paths.view(-1, len(VIEWS)), VIEWS, n // (96 * len(VIEWS)))
        report["paths"] = report.pop("answers")
        report.update(requests=n, answers=number(correct), valid_first=number(ok),
                      correct_key=number(right_key), correct_instruction=number(route),
                      valid_final=number(answer >= 0), reads=n + len(ids))
        return report, paths.view(-1, len(VIEWS)).all(1)


def study(census, trials):
    """Score earlier frozen outputs only after all selector training is complete."""
    panel = Replay.build(census)
    control, _ = panel.run()
    rows = {}
    for seed, layout, arm in product(SEEDS, LAYOUTS, ARMS):
        spec = settings(layout, seed, arm)
        name = f"{seed}-{layout}-{arm}"
        row = {}
        for prior, step in zip((9216, 36864), ENDPOINTS, strict=True):
            folder = trials / f"pilot-{name}-{step}"
            receipt = json.loads((folder/"aggregate.json").read_bytes())
            need(receipt["settings"] == spec, "Mismatched selector")
            masks = []
            for at in (prior, step):
                net, _ = restore(folder/f"{at}.pt", spec, at)
                fingerprint = identity(net)
                need(fingerprint == receipt["points"][str(at)]["model"], "Different model")
                score, strict = panel.run(net)
                row[str(at)] = dict(model=fingerprint, real=score)
                masks.append(strict)
            item = row[str(step)]
            item["change"] = change(*masks)
            for channel in ("denied", "shifted"):
                item[channel] = panel.run(net, channel)[0]
        rows[name] = row
    return dict(reader=MODEL, parent=PARENT, recording=CENSUS, views=VIEWS,
                protocol="sss.key-selection.e3-query.v1", control=control, selectors=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("census", type=Path, help="Folder for the completed four-operation recording")
    parser.add_argument("trials", type=Path, help="Parent of local pilot directories")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    configure()
    receipt = json.loads((args.census/"complete.json").read_bytes())
    spec = receipt["identity"]
    need(receipt["status"] == "COMPLETE" and spec["experiment"] == "E3-census"
         and spec["parent"] == PARENT and spec["seed"] == 7614 and spec["size"] == 30451712
         and receipt["run_id"] == digest(spec), "Unexpected recording receipt")
    raw = (args.census/"private.json").read_bytes()

    need(sha256(raw).hexdigest() == receipt["summary"]["sha256"], "Damaged recording")
    results = study(json.loads(raw), args.trials)
    with args.out.open("x") as f:
        json.dump(results, f, allow_nan=False, sort_keys=True, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
