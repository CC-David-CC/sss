"""Two-process CUDA restart check using SSS practice only."""

from collections import Counter
from pathlib import Path
import argparse
import json
import torch
from sss.records import digest
from sss_integration.ascii_school_cuda import (
    Host,
    identity,
    save_checkpoint,
    load_checkpoint,
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("run", type=Path)
    p.add_argument("mode", choices=("original", "replay"))
    args = p.parse_args()
    torch.cuda.set_per_process_memory_fraction(0.12)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    args.profile = "small"
    args.screen = False
    args.budget = 2048
    args.examples = 64
    args.rounds = 2
    args.batch = 32
    host = Host(args)
    guard = host.school.guard(host.train, None, round_examples=64, max_rounds=2)
    lessons, pools = guard._materialize(dict(lesson_ids=[]))
    cursors = Counter()

    def update(name):
        keys = guard._select(pools, list(pools), cursors, [])
        host.train(
            dict(batch_size=32, lesson_ids=keys, steps=2),
            [host.school.example(lessons[k], k) for k in keys],
            args.run / name,
            host.last,
            None,
        )
        return dict(selection=digest(keys), weight=identity(host.net), step=host.step)

    if args.mode == "original":
        args.run.mkdir(mode=0o700)
        update("prefix")
        save_checkpoint(
            args.run,
            "resume",
            dict(
                weights=host.net.state_dict(),
                optimizer=host.opt.state_dict(),
                last=host.last,
                cursors=dict(cursors),
                policy=guard.policy_id,
                step=host.step,
            ),
            2**30,
        )
        (args.run / "expected.json").write_text(json.dumps(update("continuous")))
    else:
        state = load_checkpoint(args.run / "resume.pt")
        assert state["policy"] == guard.policy_id
        host.net.load_state_dict(state["weights"])
        host.opt.load_state_dict(state["optimizer"])
        host.step = state["step"]
        host.round = 1
        host.last = state["last"]
        cursors.update(state["cursors"])
        assert identity(host.net) == host.last["candidate_sha256"]
        result = update("restarted")
        assert result == json.loads((args.run / "expected.json").read_text())
        print("RESTART MATCH", result)


if __name__ == "__main__":
    main()
