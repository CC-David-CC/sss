"""Measure the next free decision from the question and the supplied first result."""

import torch

from sss.suites.episodic_memory.second_call import EXECUTE, STOP, cases, compare, requests
from .episodic_probe import padded
from .story_dialogue import amp


@torch.inference_mode()
def decode(net, queue, device, width=8):
    """Decode only to the first terminator. No reference command constrains generation."""
    if not 1 <= width <= 8 or not queue or len(set(queue)) != len(queue):
        raise ValueError("Expected distinct inputs and a width from one to eight")
    net.eval()
    out = {}
    for j in range(0, len(queue), width):
        prefix = queue[j:j+width]
        context = [list(p) for p, _ in prefix]
        while live := [k for k, item in enumerate(prefix) if item not in out]:
            batch = padded([context[k] for k in live], device)
            last = torch.tensor([len(context[k])-1 for k in live], device=device)
            with amp(device):
                logits = net(batch)[torch.arange(len(live), device=device), last]
            if not torch.isfinite(logits).all():
                raise ValueError("Non-finite policy")
            for k, token in zip(live, logits.argmax(-1).tolist(), strict=True):
                context[k].append(token)
                start, spent = prefix[k]
                generated = len(context[k])-len(start)
                if token in (EXECUTE, STOP) or spent+generated >= 100 or len(context[k]) >= 250:
                    out[prefix[k]] = tuple(context[k][len(start):])
    return out


def score(net, mode, device, n=8, width=8):
    inputs = tuple(cases(n))
    queue = requests(inputs, mode)
    generated = decode(net, queue, device, width)
    return compare(inputs, mode, generated)


def endpoint(folder, checksum, arch, mode, *, mini=False):
    """Reload one sealed learner. Reproduce fixed panels before testing new prefixes."""
    import json
    import re

    from sss.records import digest
    from sss.suites.episodic_memory.algebra import MODES
    from sss.suites.episodic_memory.lexicon import LEX, packed
    from sss.suites.episodic_memory.worlds import VERSION
    from .dnpa_probe import identity
    from .episodic_memory import BATCH, POINTS, THROUGH, setup
    from .episodic_probe import counts, fingerprint, flags, panels
    from .structured_horizon import restore

    if arch not in ("sequence", "packet") or mode not in MODES or not re.fullmatch("[0-9a-f]{64}",checksum):
        raise ValueError("Unknown condition or missing digest")
    record = json.loads((folder/"run.json").read_bytes())
    if record["checkpoint"] != checksum:
        raise ValueError("Record disagrees with supplied digest")
    expected = [0,2] if mini else list(POINTS)
    if ([r["step"] for r in record["rows"]] != expected
            or (not mini and record["rows"][-1]["step"] != THROUGH[-1])):
        raise ValueError("Need the complete registered endpoint")
    inputs = [tuple(x) for x in record["design"]["inputs"]]
    if not mini and (len(inputs) != 3 or any(len(pair)!=2 or not all(
            re.fullmatch("[0-9a-f]{64}",v) for v in pair) for pair in inputs)):
        raise ValueError("Expected three paired input receipts")
    device = "cpu" if mini else "cuda"
    if not mini and (torch.cuda.device_count()!=1 or not torch.cuda.is_bf16_supported()):
        raise ValueError("Need the original BF16 runtime")
    torch.use_deterministic_algorithms(True)
    n = 1 if mini else 8
    groups = panels(n)
    net,opt = setup(arch,7701,device,mini)
    design = dict(version=VERSION,arch=arch,mode=mode,seed=7701,batch=BATCH,repeat=False,
                  initial=identity(net),parameters=sum(p.numel() for p in net.parameters()),
                  device=device,torch=str(torch.__version__),inputs=inputs,panels=fingerprint(groups),
                  lex=digest(LEX),grid=list(POINTS),optimizer="story_dialogue.adam",warmup=128)
    prior = restore(folder/"endpoint.pt",checksum,net,opt,design,False,device)
    del opt
    loaded = json.loads(json.dumps(prior,allow_nan=False))
    if loaded != {k:v for k,v in record.items() if k not in ("checkpoint","elapsed","peak")}:
        raise ValueError("Private record disagrees with sealed history")
    last = loaded["rows"][-1]
    net.eval()
    for name in ("atomic","composition"):
        group = groups[name]
        rows = [packed(t,mode) for _,t in group]
        if counts(flags(net,rows,device),group) != last["scores"][name]:
            raise ValueError("Original reference panel could not be reproduced")
    result = score(net,mode,device,n)
    # A separately padded, greedy batch may break a close BF16 tie differently.
    original = last["scores"]["composition"]
    result["reference"] = {k:original[k] for k in ("first","actions","given_results","exact")}
    if identity(net)!=last["model"]:
        raise ValueError("Evaluation changed the model")
    return dict(arch=arch,mode=mode,step=last["step"],seed=design["seed"],
                parameters=design["parameters"],checkpoint=checksum,panels=design["panels"],**result)


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("checksum")
    parser.add_argument("arch",choices=("packet","sequence"))
    parser.add_argument("mode",choices=("compact","sql","packet"))
    print(json.dumps(endpoint(**vars(parser.parse_args())),sort_keys=True,allow_nan=False))
