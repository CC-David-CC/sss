"""Fixed arithmetic transfer probes for compatible 30M language checkpoints."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.move_dialogue import VOCAB
from .story_dialogue import TextModel, boundary_ids, N
from .story_dialogue_corpus import EOD, V, encode


def load_model(data, path, stamp):
    if file_sha256(path) != stamp:
        raise ValueError("Checkpoint mismatch")
    raw = torch.load(path, map_location="cpu", weights_only=True)
    info = raw.get("head") or raw["info"]
    if (info["lexicon"] != file_sha256(data / "lex.json") or info["parameters"] != N
            or info["model"] not in ("packet", "sequence")):
        raise ValueError("Wrong model or vocabulary")
    net = TextModel(info["model"] == "packet", boundary_ids(data))
    net.load_state_dict(raw["net"])
    words = [bytes.fromhex(x) for x in json.loads((data / "lex.json").read_bytes())]
    vocab = {word: i for i, word in enumerate(words)}
    if len(vocab) != V-256:
        raise ValueError("Bad vocabulary")
    return net.eval(), vocab


def prompts(vocab, wrapper):
    rows = []
    for a in range(5):
        for b in range(5):
            query = f"What is {a}+{b}?"
            ids = encode(query.encode(), vocab)[:-1]
            if wrapper:
                ids = [VOCAB["<user>"], *ids, VOCAB["<bot>"]]
            rows.append((query, ids, str(a+b)))
    return rows


@torch.inference_mode()
def arithmetic(net, vocab, wrapper):
    decode = [b.decode(errors="replace") for b in vocab] + [chr(i) for i in range(256)]
    rows = prompts(vocab, wrapper)
    x = torch.tensor([r[1] for r in rows], device=net.word.weight.device)
    n = x.size(1)
    for _ in range(12):
        token = net(x, last=True).argmax(-1)
        x = torch.cat((x, token[:, None]), 1)
    spoken = "zero one two three four five six seven eight".split()
    checks = []
    for seq, (_, _, target) in zip(x[:, n:].tolist(), rows, strict=True):
        words = []
        for t in seq:
            if t in (VOCAB["<end>"], vocab[EOD.encode()]):
                break
            words.append(decode[t])
        checks.append((words, bool(words and words[0] in (target, spoken[int(target)]))))
    return dict(two_plus_two=checks[12][0], starts_correct=checks[12][1],
                correct_first=sum(ok for _, ok in checks), total=len(checks),
                distinct_first=len({tuple(s[:1]) for s, _ in checks}))


@torch.inference_mode()
def wording(net, vocab):
    queries = ("two plus two", "What is two plus two?", "How much is two plus two?",
               "two plus two is", "2+2=")
    cases = {}
    for q in queries:
        ids = encode(q.encode(), vocab)[:-1]
        for kind, p in (("plain", ids), ("chat", [VOCAB["<user>"], *ids, VOCAB["<bot>"]])):
            cases.setdefault(len(p), []).append((q+" "+kind, p))
    decode = [b.decode(errors="replace") for b in vocab] + [chr(i) for i in range(256)]
    result = {}
    for n, rows in cases.items():
        x = torch.tensor([p for _, p in rows], device=net.word.weight.device)
        for _ in range(12):
            x = torch.cat((x, net(x, last=True).argmax(-1)[:, None]), 1)
        for (q, _), seq in zip(rows, x[:, n:].tolist(), strict=True):
            words = []
            for idx in seq:
                if idx in (VOCAB["<end>"], vocab[EOD.encode()]):
                    break
                words.append(decode[idx])
            result[q] = dict(first=bool(words and words[0] in ("4", "four")),
                             contains=bool({"4", "four"} & set(words)))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    for line in args.manifest.read_text().splitlines():
        entry = json.loads(line)
        net, vocab = load_model(args.data, Path(entry["path"]), entry["sha256"])
        print(json.dumps(dict(id=entry["id"], sha256=entry["sha256"],
                              plain=arithmetic(net, vocab, False),
                              chat=arithmetic(net, vocab, True),
                              wording=wording(net, vocab))), flush=True)


if __name__ == "__main__":
    main()
