"""Optional frozen SSS readout replay with a local Qwen4 table and two native libraries.

Run within a private experiment directory. The same working set is used by
both architectures and every adapter. See docs/residual/engram-reuse.
"""

import argparse
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import struct
import time

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from sss_integration import story_dialogue as sd, story_dialogue_corpus as sc

ROOT = Path.cwd()
V, W, M = 4096, 16, 48
N = 96


def verify_mode():
    if not __debug__:
        raise RuntimeError("Run with checks enabled")
    if not getattr(os, "POSIX_FADV_RANDOM", None):
        raise RuntimeError("The table reader needs POSIX file advice support")


def checksum(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def say(**kw):
    print(json.dumps(kw), flush=True)


def get_tokens():
    import tiktoken, qwen4_tokenizer as qt

    enc = tiktoken.Encoding(
        name="qwen4-ordinary",
        pat_str=qt.PATTERN,
        mergeable_ranks=qt._ranks(Path("tiktoken.model").read_bytes()),
        special_tokens={},
    )
    vocab = {bytes.fromhex(x): i for i, x in enumerate(json.loads(Path("lex.json").read_bytes()))}
    seen = set()
    data = {}
    for fold in ["valid", "train"]:
        for name in ["story", "dialogue"]:
            is_story = name == "story"
            idx = (0 if is_story else 2) + int(fold == "valid")
            docs = list(sc.documents(Path(sc.SOURCES[idx][0]), is_story))[:-1]
            rng = np.random.default_rng(2458 + idx)
            rng.shuffle(docs)
            sample = []
            target = M if fold == "valid" else N
            for doc in docs:
                ids = sc.encode(doc, vocab)[:-1]
                if len(ids) < 48:
                    continue
                # normalize to a visible string using SSS IDs only, never the next symbol
                start = int(rng.integers(0, len(ids) - 47))
                span = tuple(ids[start : start + 48])
                if span[:47] in seen or sc.signature(doc) in seen:
                    continue
                seen.update((span[:47], sc.signature(doc)))
                sample.append(span)
                if len(sample) == target:
                    break
            assert len(sample) == target, (name, fold, len(sample), len(docs))
            data[fold, name] = sample
    inputs = np.array(
        sum([data[f, k] for f in ["train", "valid"] for k in ["story", "dialogue"]], [])
    )
    rev = {i: b for b, i in vocab.items()}

    def show(ids):
        text = bytearray()
        prev = False
        for t in ids:
            if t >= V - 256:
                if not prev and text:
                    text.extend(b" ")
                text.append(t - (V - 256))
                prev = True
            else:
                if text:
                    text.extend(b" ")
                text.extend(rev[t])
                prev = False
        return text.decode("utf8", errors="replace")

    hist = []
    for row in inputs:
        for k in range(32, 48):
            ids = enc.encode_ordinary(show(row[:k]))
            assert len(ids) >= 3
            hist.append(ids[-3:])
    rows = np.array(hist, dtype=np.int32)
    distinct = set(map(tuple, rows[: N * 2 * W]))
    new = np.array([tuple(z) not in distinct for z in rows[N * 2 * W :]])
    return inputs, rows, new


def features(hist):
    idx = C.CDLL("./indices.so").indices
    idx.argtypes = [C.c_void_p, C.c_int, C.c_void_p, C.c_void_p]
    idx.restype = C.c_uint64
    a = np.empty((len(hist), 16), dtype=np.uint32)
    b = np.empty_like(a)
    count = idx(hist.ctypes.data, len(hist), a.ctypes.data, b.ctypes.data)
    assert (
        (count + 511) // 512 * 512 == 160003584
        and (a != b).all()
        and a.max() < count
        and b.max() < count
    )
    addr, inverse = np.unique(np.vstack((a, b)).reshape(-1), return_inverse=True)
    f = Path(os.environ["QWEN4_BF16_GGUF"])
    raw = np.empty((len(addr), 128), np.uint16)
    with open(f, "rb", buffering=0) as fp:
        header = fp.read(256)
        assert b"per_layer_token_embd.weight" in header and struct.unpack_from(
            "<QQIQ", header, 226
        ) == (128, 160003584, 30, 0)
        assert f.stat().st_size == 40960917760
        os.posix_fadvise(fp.fileno(), 0, 0, os.POSIX_FADV_RANDOM)
        for start in range(0, len(addr), 256):
            block = addr[start : start + 256]
            for r in block:
                os.posix_fadvise(fp.fileno(), 256 + int(r) * 256, 256, os.POSIX_FADV_WILLNEED)
            time.sleep(0.075)
            for i, r in enumerate(block):
                raw[start + i] = np.frombuffer(
                    os.pread(fp.fileno(), 256, 256 + int(r) * 256), np.uint16
                )
            if start % 16384 == 0:
                say(read=start, total=len(addr))
    x = (raw.astype(np.uint32) << 16).view(np.float32)
    lib = C.CDLL(os.environ["GGML_LIB"])
    q = np.empty((len(addr), 72), np.uint8)
    back = np.empty_like(x)
    for fname, src, dest in [("quantize_row_iq4_nl_ref", x, q), ("dequantize_row_iq4_nl", q, back)]:
        fn = getattr(lib, fname)
        fn.argtypes = [C.c_void_p, C.c_void_p, C.c_int64]
        fn.restype = None
        fn(src.ctypes.data, dest.ctypes.data, x.size)
    assert np.isfinite(x).all() and np.isfinite(back).all()
    take = torch.from_numpy(inverse.reshape(2, -1).copy()).long()
    full = torch.from_numpy(x)[take[0]].reshape(len(hist), -1)
    low = torch.from_numpy(back)[take[0]].reshape(len(hist), -1)
    wrong = torch.from_numpy(x)[take[1]].reshape(len(hist), -1)
    badlow = torch.from_numpy(back)[take[1]].reshape(len(hist), -1)
    corr = F.cosine_similarity(full, low)
    assert corr.mean() > 0.90 and torch.equal(
        full[:1], torch.from_numpy(x)[take[0, :16]].reshape(1, -1)
    )
    say(
        active_rows=count,
        aligned_unique=len(np.unique(a)),
        all_unique=len(addr),
        mean_cos=float(corr.mean()),
        p05_cos=float(torch.quantile(corr, 0.05)),
        relative_l2=float(torch.linalg.norm(full - low) / torch.linalg.norm(full)),
        active_bytes=len(addr) * 256,
        iq_bytes=q.nbytes,
        full_hash=hashlib.sha256(raw).hexdigest(),
        iq_hash=hashlib.sha256(q).hexdigest(),
    )
    return full, low, wrong, badlow


def prepare():
    say(start=time.time())
    inputs, hist, new = get_tokens()
    say(windows=len(inputs), novel=int(new.sum()), token_rows=len(hist))
    banks = features(hist)
    torch.save((torch.from_numpy(inputs), banks, torch.from_numpy(new)), "features.pt")
    say(ready=True)


def run(path, kind, seedlist, epochs):
    verify_mode()
    X, features, novel = torch.load("features.pt", weights_only=True, mmap=True)
    assert list(X.shape) == [2 * (N + M), 48]
    A, B, C, D = features
    T = 2 * N * W
    y = X[:, 32:].reshape(-1)
    expected = {
        "packet": "0117c30a56c6712ac88052ad23f559d71deedaaa1f7ec6ef29a1afa79d073329",
        "sequence": "e6c3840d55c299b34a962634e398e7638474f0de631cf97c450dd3529c509b63",
    }
    assert checksum(path) == expected[kind]
    d = torch.load(path, mmap=True, weights_only=True, map_location="cpu")
    assert (
        d["info"]["model"] == kind
        and d["info"]["seed"] == 7310
        and d["info"]["lexicon"] == checksum("lex.json")
    )
    assert d["info"]["limits"] == (65536, 16384) and d["step"] == 16384 and d["stage"] == "dialogue"
    net = sd.TextModel(kind == "packet", sd.boundary_ids(ROOT))
    net.load_state_dict(d["net"], strict=True, assign=True)
    net.eval().requires_grad_(False)
    weight = net.word.weight
    assert sum(p.numel() for p in net.parameters()) == 30482944
    # The exact hidden states passed to the tied token output head.
    z = []
    tap = net.norm.register_forward_hook(
        lambda module, inputs, out: z.append(out[:, 31:47, :].clone())
    )
    for i in range(0, len(X), 8):
        out = net(X[i : i + 8, :47])
        if i == 0:
            torch.testing.assert_close(F.linear(z[0], weight), out[:, 31:47], rtol=1e-4, atol=1e-4)

    tap.remove()
    H = torch.cat(z).reshape(-1, 512)
    # Independent check that adding future words cannot alter the first scored state.
    torch.testing.assert_close(
        net(X[:4, :32], last=True), F.linear(z[0][:4, 0], weight), atol=0.0002, rtol=0.0001
    )
    assert not H.requires_grad and not weight.requires_grad

    def normalize(x):
        return F.normalize(x, dim=1) * x.shape[1] ** 0.5

    arms = {"BF16": A, "IQ4_NL": B, "wrong_BF16": C, "wrong_IQ4_NL": D, "state": H}

    def norm_features(feat):
        return normalize(feat).repeat(1, 4) if feat.shape[1] == 512 else normalize(feat)

    masks = dict(
        all=torch.ones(len(novel), dtype=torch.bool),
        story=torch.arange(len(novel)) < M * W,
        dialogue=torch.arange(len(novel)) >= M * W,
        new3=novel,
        seen3=~novel,
    )

    @torch.no_grad()
    def metrics(h):
        logits = F.linear(h, weight)
        loss = F.cross_entropy(logits, y[T:], reduction="none")
        acc = (logits.argmax(1) == y[T:]).float()
        return {
            k: [round(loss[m].double().mean().item(), 7), int(acc[m].sum()), int(m.sum())]
            for k, m in masks.items()
        }, loss.reshape(-1, W).mean(1)

    base, bl = metrics(H[T:])
    positive, _ = metrics(H[T:] + F.normalize(weight[y[T:]]) * 60)
    say(
        before_check=base,
        after_check=positive,
        scale=float(weight.norm(dim=1).mean()),
        h_norm=float(H.norm(dim=1).mean()),
        finite=bool(H.isfinite().all()),
    )
    # Deliberate label access for a scoring diagnostic only. Keep the first failed oracle untouched above.
    direction = weight[y[T:]] - F.softmax(F.linear(H[T:], weight), dim=1) @ weight
    gradient_check, _ = metrics(H[T:] + 0.5 * direction)
    say(oracle_step=gradient_check["all"])
    assert gradient_check["all"][0] < base["all"][0] and gradient_check["all"][1] > base["all"][1]
    say(
        kind=kind,
        base=base,
        direct_injection=positive["all"],
        params=sum(p.numel() for p in net.parameters()),
        time=time.time(),
    )
    for seed in seedlist:
        perm = torch.Generator().manual_seed(seed + 17)
        batches = [torch.randperm(T, generator=perm).split(128) for j in range(epochs)]
        group = {}
        for name, raw in arms.items():
            feat = norm_features(raw)
            verify_mode()
            torch.manual_seed(seed)
            model = nn.Sequential(
                nn.Linear(2048, 64, bias=False), nn.SiLU(), nn.Linear(64, 512, bias=False)
            )
            nn.init.zeros_(model[-1].weight)
            assert sum(p.numel() for p in model.parameters()) == 163840
            opt = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.01)
            for epoch, bs in enumerate(batches, 1):
                for idx in bs:
                    opt.zero_grad(set_to_none=True)
                    pred = F.linear(H[idx] + model(feat[idx]), weight)
                    loss = F.cross_entropy(pred, y[idx])
                    assert torch.isfinite(loss)
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
                    opt.step()
                if epoch in ({1, 4, epochs} if N == 96 else {1, 2, epochs}):
                    with torch.no_grad():
                        train = F.cross_entropy(F.linear(H[:T] + model(feat[:T]), weight), y[:T])
                        held, gl = metrics(H[T:] + model(feat[T:]))
                        ablate = {}
                        if name in ["BF16", "IQ4_NL"]:
                            for intervention in [
                                "wrong_" + name,
                                "IQ4_NL" if name == "BF16" else "BF16",
                            ]:
                                ablate[intervention] = metrics(
                                    H[T:] + model(norm_features(arms[intervention][T:]))
                                )[0]["all"]
                        say(
                            arch=kind,
                            seed=seed,
                            arm=name,
                            epoch=epoch,
                            train=round(train.item(), 7),
                            dev=held,
                            swap=ablate,
                        )
                    if epoch == epochs:
                        group[name] = gl
            del opt, model, feat
        torch.save({"none": bl, **group}, f"{kind}-{seed}-windowloss.pt")
        say(seed_end=seed, time=time.time())
    verify_mode()


def main():
    global N
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["prepare", "packet", "sequence"])
    p.add_argument("--per-source", type=int, choices=[96, 288], default=96)
    p.add_argument("--seeds", type=int, nargs="+", default=[101, 102, 103])
    args = p.parse_args()
    verify_mode()
    N = args.per_source
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    if args.stage == "prepare":
        if Path("features.pt").exists():
            raise FileExistsError("Use a fresh directory")
        prepare()
    else:
        if any(Path(f"{args.stage}-{s}-windowloss.pt").exists() for s in args.seeds):
            raise FileExistsError("Use a fresh output directory")
        path = "language.pt" if args.stage == "packet" else "sequence.pt"
        run(path, args.stage, args.seeds, 12 if N == 96 else 4)


if __name__ == "__main__":
    main()
