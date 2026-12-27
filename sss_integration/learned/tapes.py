"""Verify discrete reader tapes against a sealed anchor, without loading an optimizer."""

import json

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import bank
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import stable
from .controller import Census
from .replay import DOCS, PROTOCOL, TOKENIZER, checked_index, identity_of
from .online import census


def anchor(root, seed):
    entry, _ = checked_index(18+seed-7612)
    rid = identity_of(entry)
    folder = root/digest(rid)
    receipt = json.loads((folder/"complete.json").read_bytes())
    need(receipt["identity"] == rid and receipt["run_id"] == folder.name
         and receipt["save"] == entry["checkpoint"] and receipt["status"] == "COMPLETE"
         and receipt["step"] == 49152, "Wrong P4 anchor")
    raw = stable(folder/"private.json", receipt["summary"]["sha256"])
    data = json.loads(raw)
    need(data["entry"] == entry and data["protocol"] == digest(PROTOCOL)
         and data["tokenizer"] == digest(TOKENIZER) and data["code"] == receipt["code"], "Bad census")
    return data


def planned(split, *, length=2, binary=False, confirm=False):
    need((split == "confirm") == confirm, "Confirmation locked")
    hashes = json.loads((DOCS/"learned-composition/banks.json").read_bytes())
    graphs = bank(split, length, binary)
    need(digest(graphs) == hashes[f"{'binary' if binary else length}/{split}"], "Table bank changed")
    return graphs


def historical(parent, split):
    graphs = planned(split, binary=True)
    need(parent["splits"][split] == digest([r[0] for r in graphs]), "Split changed")
    raw = parent["panels"][split]["single"]
    tape = torch.stack([torch.tensor(raw[k]) for k in ("30", "26")], 2).unsqueeze(1)
    return graphs, Census(tape)


def expand(net, parent, split):
    graphs = planned(split)
    archive = parent["panels"][split]["single"]
    reader, proof = census(net, graphs, archived=archive)
    need(proof["reader"] == parent["entry"]["model"], "Different reader")
    return dict(reader=proof, split=split, parent=parent["entry"]["checkpoint"],
                tokenizer=digest(TOKENIZER), tape=reader.tokens.tolist())


def expanded(parent, data, split):
    graphs = planned(split)
    proof = data["reader"]
    need(proof["reader"] == parent["entry"]["model"] and proof["tables"] == digest(graphs)
         and data["split"] == split and data["tokenizer"] == digest(TOKENIZER)
         and proof["batch"] == 32 and data["parent"] == parent["entry"]["checkpoint"]
         and digest(data["tape"]) == proof["digest"] and proof["calls"] == len(graphs)*192, "Wrong tape")
    t = torch.tensor(data["tape"])
    _, known = historical(parent, split)
    need(torch.equal(t[:, :1], known.tokens[:len(t)]), "Original field drift")
    return graphs, Census(t)
