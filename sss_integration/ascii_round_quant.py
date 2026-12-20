"""Read-only round evaluation. GGML reference codecs, same PyTorch evaluator."""

import argparse
from collections import Counter
import ctypes as ct
import gzip
import json
from pathlib import Path
import torch
from sss.records import file_sha256
from sss.suites.ascii_school.stability import validation
from sss.suites.ascii_school.school import verify
from sss_integration.ascii_precision import codes
from sss_integration.ascii_school_cuda import load_checkpoint, identity, make_net
from sss_integration.ascii_research import score


class GGML:
    def __init__(self, path):
        self.lib = lib = ct.CDLL(str(path.resolve()))
        self.sha = file_sha256(path)
        lib.ggml_type_size.restype = ct.c_size_t
        lib.ggml_blck_size.restype = ct.c_int64
        lib.ggml_type_name.restype = ct.c_char_p
        for bits, code, size in ((4, 12, 144), (6, 14, 210)):
            if (
                lib.ggml_type_name(code).lower() != f"q{bits}_k".encode()
                or lib.ggml_blck_size(code) != 256
                or lib.ggml_type_size(code) != size
            ):
                raise ValueError("Unexpected GGML ABI")
            for name in (f"quantize_row_q{bits}_K_ref", f"dequantize_row_q{bits}_K"):
                fn = getattr(lib, name)
                fn.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_int64]
                fn.restype = None

    def convert(self, t, bits):
        if (
            bits not in (4, 6)
            or t.shape[-1] % 256
            or t.dtype != torch.float32
            or t.device.type != "cpu"
        ):
            raise ValueError("Expected float32 CPU rows divisible by 256")
        x = t.contiguous()
        packed = torch.empty(
            x.numel() // 256 * (144 if bits == 4 else 210), dtype=torch.uint8
        )
        y = torch.empty_like(x)
        getattr(self.lib, f"quantize_row_q{bits}_K_ref")(
            x.data_ptr(), packed.data_ptr(), x.numel()
        )
        getattr(self.lib, f"dequantize_row_q{bits}_K")(
            packed.data_ptr(), y.data_ptr(), x.numel()
        )
        if not y.isfinite().all():
            raise ValueError("Invalid restored tensor")
        return y, len(packed)


@torch.no_grad()
def evaluate(net, state, reference, pairs, skills, codec):
    results = {}
    for kind in ("fp32", "bf16", "sym8", "sym4", "q4_k", "mixed_k"):
        size = 0
        for name, w in net.named_parameters():
            x = state[name].cpu()
            if w.ndim < 2 or kind == "fp32":
                out, n = x, 4 * x.numel()
            elif kind == "bf16":
                out, n = x.bfloat16(), 2 * x.numel()
            elif kind.startswith("sym"):
                bits = int(kind[-1])
                q, s = codes(x, bits)
                out, n = (q * s).view_as(x), x.numel() * bits // 8 + 4 * s.numel()
            else:
                bits = (
                    6
                    if kind == "mixed_k"
                    and (name == "embed.weight" or ".qkv." in name or ".o." in name)
                    else 4
                )
                out, n = codec.convert(x, bits)
            w.copy_(out)
            size += n
        hits, loss = score(net, pairs, 2048)
        passed = set(hits)
        if kind == "fp32" and passed != reference:
            raise ValueError("Original evaluation changed")
        counts = Counter(skills[k] for k in hits)
        results[kind] = dict(
            bytes=size,
            exact=len(hits),
            loss=loss,
            gained=len(passed - reference),
            lost=len(reference - passed),
            skills={k: counts[k] for k in sorted(set(skills.values()))},
        )
    return results


def fixtures(bank):
    skills = validation(bank)
    with gzip.open(bank / "validation.jsonl.gz", "rb") as f:
        pairs = [(r["id"], verify(r)) for r in map(json.loads, f)]
    return pairs, skills


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("library", type=Path)
    p.add_argument("checkpoint", type=Path, nargs="+")
    args = p.parse_args()
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(0.08)
    codec = GGML(args.library)
    pairs, skills = fixtures(args.bank)
    net = make_net("small")
    for path in args.checkpoint:
        packet = load_checkpoint(path)
        net.load_state_dict(packet["weights"])
        meta = packet["meta"]
        if identity(net) != meta["candidate"]["candidate_sha256"]:
            raise ValueError("Invalid weights")
        results = evaluate(
            net, packet["weights"], set(meta["passed"]), pairs, skills, codec
        )
        print(
            json.dumps(
                dict(
                    candidate=meta["candidate"]["candidate_sha256"],
                    round=meta["round"],
                    ggml=codec.sha,
                    scores=results,
                )
            ),
            flush=True,
        )
