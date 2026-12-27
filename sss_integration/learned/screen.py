"""Single bounded online comparison. The command never admits a new treatment."""

import argparse
import json

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import MODES, READINGS
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import key
from ..dnpa_probe import identity
from .bridge import allocated, stream_options
from .controller import SETTINGS
from .evaluate import evaluate, require_equal
from .online import Live
from .replay import DOCS, checked_index
from .tapes import anchor, planned
from .train import bootstrap, load_data, reading, SPLITS

# Separated for resumable read-only comparisons. Every row has its own grant and receipt.
BUNDLES = ("supplied", "learned", "ordinary", "zero", "shift", "donor", "depth", "depth-reference")
REFERENCES = {"supplied", "depth-reference"}
EDITS = {"ordinary", "zero", "shift", "donor"}


def validate(bundle, arm, length, step):
    need(bundle in BUNDLES and arm in MODES and step in READINGS[-2:] and length in (2, 3, 4, 8),
         "Unregistered comparison")
    need(length == 2 or bundle.startswith("depth"), "Wrong panel")
    if bundle in REFERENCES:
        need(step == READINGS[-1] and arm in ("binary", "balanced"), "Do not duplicate a shared control")
    if bundle in EDITS:
        need(arm == "balanced", "E4 requires a balanced controller")
    if bundle.startswith("depth"):
        need(arm in ("balanced", "curriculum"), "Wrong depth cohort")


def _run(net, model, graphs, arm, modes, bundle, length, guard, *, oracle=False):
    result = {}
    for mode, change in modes:
        guard()
        reader = Live(net, graphs, mode, change)
        result[mode] = evaluate(model, reader, graphs, arm, depth=bundle.startswith("depth"),
                                length=length, assist=oracle, check=guard)
    return result


def subpanel(net, model, graphs, arm, bundle, length, guard, *, discrete=None, earlier=None):
    label = "balanced" if arm == "curriculum" else arm
    need((model is None) == (bundle in REFERENCES), "Wrong policy")
    if bundle in REFERENCES:
        result = _run(net, None, graphs, label, [("plain", "unchanged")], bundle, length, guard)
        if bundle == "depth-reference":
            result["oracle"] = _run(net, None, graphs, label, [("plain", "unchanged")],
                                    bundle, length, guard, oracle=True)["plain"]
        else:
            result.update(_run(net, None, graphs, label, [("token", "shift")], bundle, length, guard))
            if discrete is not None:
                require_equal(result["plain"], evaluate(None, discrete, graphs, label, check=guard))
        return result
    if bundle == "learned":
        modes = [("plain", "unchanged"), ("token", "unchanged")]
        result = _run(net, model, graphs, label, modes, bundle, length, guard)
        require_equal(result["plain"], result["token"])
        if earlier is not None:
            require_equal(earlier, result["plain"])
        if arm == "binary":
            shifted = _run(net, model, graphs, label, [("token", "shift")], bundle, length, guard)
            result["shifted"] = shifted["token"]
        return result
    change = "unchanged" if bundle in ("ordinary", "depth") else bundle
    modes = [("token", change), ("latent", change)]
    if bundle == "ordinary":
        modes.insert(1, ("onehot", change))
    result = _run(net, model, graphs, label, modes, bundle, length, guard)
    if bundle == "ordinary":
        require_equal(result["token"], result["onehot"])
        if earlier is not None:
            require_equal(earlier, result["token"])
    return result


def main():
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    stream_options(parser)
    parser.add_argument("bundle", choices=BUNDLES)
    parser.add_argument("split", choices=SPLITS+("confirm",))
    parser.add_argument("arm", choices=MODES)
    parser.add_argument("step", type=int)
    parser.add_argument("length", type=int)
    parser.add_argument("--expanded", type=Path)
    parser.add_argument("--policies", type=Path)
    args = parser.parse_args()
    validate(args.bundle, args.arm, args.length, args.step)
    e, _ = checked_index(args.index)
    seed = e["seed"]
    parent = anchor(args.anchors, seed)
    confirm = args.split == "confirm"
    depth = args.bundle.startswith("depth")
    if depth:
        need(args.split != "practice", "Depth is for independent development or confirmation")
    need(args.arm == "binary" or args.split != "practice" or args.bundle in ("supplied", "learned"),
         "Use the registered four-operation panels")
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    _, datasets = load_data(args.anchors, seed, args.arm, args.expanded)
    model, tape, earlier, state_pin = None, None, None, None
    if not confirm and not depth:
        tape = datasets[args.split][1]
    if args.bundle not in REFERENCES:
        need(args.policies is not None, "Missing frozen controller")
        record, *_ = bootstrap(seed, args.arm, datasets, args.policies, e)
        model, _, saved, meta = reading(args.policies, record, args.step)
        state_pin = meta["sha256"]
        if tape is not None:
            earlier = saved["panels"][args.split]
        del saved
    bank_ids = json.loads((DOCS/"learned-composition/banks.json").read_bytes())
    bank_id = bank_ids[f"{'binary' if args.arm == 'binary' else args.length}/{args.split}"]
    config = dict(version="frozen-comparison-v1", arm=args.arm, bundle=args.bundle,
                  step=args.step, panel=args.split, length=args.length, controller=state_pin,
                  reader=e["model"], settings=SETTINGS)
    mark = key("online-"+args.bundle, digest(config), e["checkpoint"], args.arm,
               e["parameters"], seed, digest([args.split, args.length, args.step]), bank_id)
    with allocated(args, mark, parent) as ctx:
        if not ctx:
            return
        net, guard, result = ctx
        if confirm:
            release = json.loads(args.grant.read_bytes()).get("confirmation")
            need(release and release["sealed"] and release["no_tuning"]
                 and release["candidates_frozen"] and release["seeds"] == [7612, 7613, 7614]
                 and digest(config) in release["locked_comparisons"], "Confirmation sealed")
        graphs = planned(args.split, length=args.length, binary=args.arm == "binary", confirm=confirm)
        pin = identity(model) if model is not None else None
        evidence = subpanel(net, model, graphs, args.arm, args.bundle, args.length, guard,
                            discrete=tape, earlier=earlier)
        need(model is None or identity(model) == pin, "Controller mutated")
        result.update(config=config, policy=pin, results=evidence,
                      calls=sum(x["cost"]["calls"] for x in evidence.values()))


if __name__ == "__main__":
    main()
