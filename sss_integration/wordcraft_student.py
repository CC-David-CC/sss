"""Offline canonical next-action diagnostic. No tool execution."""

import argparse
import json
from pathlib import Path
import torch
from sss.suites import wordcraft
from sss.suites.ascii_school import chat
from sss_integration.ascii_school_cuda import identity, make_net, load_checkpoint
from sss_integration.ascii_research import score

SIGNATURES = "mcp__wordcraft: new_document(template), get_text(doc), inspect_document(doc), type_text(doc,text), select_text(doc,text,occurrence), execute(doc,command,params), save_document(doc,path), open_document(path). Commands: edit.undo, edit.redo, format.set."


def encode(case):
    prefix = (
        bytes([chat.BOS, chat.DEVELOPER])
        + chat.chars(SIGNATURES)
        + bytes([chat.EOM, chat.USER])
        + chat.chars(case["prompt"])
        + bytes([chat.EOM, chat.ASSISTANT])
    )
    answer = (
        bytes([chat.CALL])
        + chat.chars(chat.compact(case["expected"]))
        + bytes([chat.END_CALL, chat.END_TURN])
    )
    return prefix + answer, bytes(len(prefix)) + bytes([1]) * len(answer)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("checkpoint", type=Path)
    p.add_argument("--count", type=int, default=32)
    p.add_argument("--seed", default="wordcraft-transfer-v1")
    args = p.parse_args()
    torch.cuda.set_per_process_memory_fraction(0.08)
    torch.use_deterministic_algorithms(True)
    state = load_checkpoint(args.checkpoint)
    net = make_net("small")
    net.load_state_dict(state["weights"])
    sha = identity(net)
    if state["meta"]["candidate"]["candidate_sha256"] != sha:
        raise ValueError("Mismatched weights")
    levels = dict.fromkeys(wordcraft.SKILLS, 1)
    rows = wordcraft.panel(args.seed, levels, args.count)
    hits, loss = score(net, [(r["id"], encode(r)) for r in rows], 2048)
    print(
        json.dumps(
            dict(
                round=state["meta"]["round"],
                candidate=sha,
                count=args.count,
                seed=args.seed,
                loss=loss,
                correct={
                    s: sum(r["id"] in hits for r in rows if r["skill"] == s)
                    for s in levels
                },
            )
        )
    )


if __name__ == "__main__":
    main()
