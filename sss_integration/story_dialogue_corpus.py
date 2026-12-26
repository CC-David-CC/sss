"""Prepare private token streams from locally provided, pinned source files."""

import argparse
from array import array
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

from sss.records import file_sha256
from sss.suites.ascii_school.move_dialogue import WORDS

SOURCES = (
    ("TinyStoriesV2-GPT4-train.txt", 2227753162,
     "6418d412de72888f52b5142c761ac21a582f7d1166f0bfbdb5f03ccfdec90443"),
    ("TinyStoriesV2-GPT4-valid.txt", 22502601,
     "6874bae9a4c1a4e7edcf0e53b86c17817e9cf881fc75ff2368da457b80c0585d"),
    ("tinydialogue_train_ordered.txt", 141294602,
     "ce7b4a757d23ae22fac27f12724c4a2467a32e6d89f1cf8e5ba801f069865687"),
    ("tinydialogue_val_ordered.txt", 25376876,
     "9ce903171cfc42963c3c3e6bbc2fcb04af5d50e653729086d9d2c92aaa526bdb"),
)
EOD = "<doc>"
V = 4096
LEX = re.compile(rb"[a-z]+|[0-9]|[^a-z0-9\s]")


def units(text):
    return LEX.findall(text.lower().replace(b"\\n", b"\n"))


def documents(path, stories):
    with path.open("rb") as stream:
        if not stories:
            for line in stream:
                if line.strip():
                    yield line.strip()
            return
        doc = []
        for line in stream:
            if line.strip() == b"<|endoftext|>":
                if doc:
                    yield b"".join(doc).strip()
                doc.clear()
            else:
                doc.append(line)
        if doc:
            yield b"".join(doc).strip()


def signature(doc):
    return hashlib.sha256(b" ".join(units(doc))).digest()


def vocabulary(path, excluded, limit=24000):
    counts = Counter()
    used = 0
    for text in documents(path, True):
        if signature(text) in excluded:
            continue
        counts.update(units(text))
        used += 1
        if used == limit:
            break
    # Reserve the task grammar for both baselines. Non-dictionary words fall back to bytes.
    words = [word.encode() for word in WORDS + [EOD]]
    known = set(words)
    words.extend(t for t, _ in counts.most_common() if t not in known)
    return {word: i for i, word in enumerate(words[:V-256])}


def encode(doc, vocab):
    seq = []
    for tok in units(doc):
        if tok in vocab:
            seq.append(vocab[tok])
        else:
            seq.extend(V-256+i for i in tok)
    seq.append(vocab[EOD.encode()])
    return seq


def prepare(directory, dest):
    if sys.byteorder != "little" or array("H").itemsize != 2:
        raise ValueError("Expected little endian, two-byte token packing")
    if dest.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Choose a private directory outside the project")
    dest.mkdir(mode=0o700)
    files = [directory/file for file, _, _ in SOURCES]
    for path, (_, size, sha) in zip(files, SOURCES, strict=True):
        if path.stat().st_size != size or file_sha256(path) != sha:
            raise ValueError("Source mismatch")
    reserved = {signature(doc) for i in (1, 3) for doc in documents(files[i], i == 1)}
    vocab = vocabulary(files[0], reserved)
    (dest/"lex.json").write_text(json.dumps([k.hex() for k in vocab]))
    print("vocabulary", len(vocab), "reserved", len(reserved), flush=True)
    for i in (1, 3, 2, 0):
        data = dest/("stories", "stories-val", "dialogue", "dialogue-val")[i]
        count = removed = 0
        with data.with_suffix(".tmp").open("xb") as out:
            for doc in documents(files[i], i < 2):
                if not doc:
                    continue
                if i % 2 == 0 and signature(doc) in reserved:
                    removed += 1
                    continue
                out.write(array("H", encode(doc, vocab)).tobytes())
                count += 1
                if count % 100000 == 0:
                    print(data.name, count, out.tell()//2, flush=True)
        data.with_suffix(".tmp").rename(data)
        print(data.name, count, "removed", removed, "tokens", data.stat().st_size//2,
              file_sha256(data), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    prepare(args.directory, args.dest)
