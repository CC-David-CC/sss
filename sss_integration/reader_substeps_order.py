"""Bind the order comparison to its original initializations and random states."""

from hashlib import sha256

import torch

from sss.suites.ascii_school.reader_substeps_order import COMMON, INITIAL, parent
from .dnpa_probe import identity
from .reader_ba_long import require
from .reader_substeps import initialized


def rng(device):
    return torch.get_rng_state(), torch.cuda.get_rng_state() if device == "cuda" else None


def rng_pins(device):
    return tuple(sha256(x.numpy().tobytes()).hexdigest() if x is not None else None for x in rng(device))


def start(block, device, *, mini=False):
    """Build the empty optimizer. Only the two new V prefixes may update from this state."""
    predecessor = parent(*block)
    init, stream, _, _ = block
    require(device in ("cuda", "cpu"), "Unrecognized device")
    net, opt = initialized(init, True, device, mini)
    initial = identity(net)
    require(not opt.state and (mini or (initial == INITIAL[init] and sum(p.numel() for p in net.parameters())
                                        == 30451712)), "Wrong initialization")
    if init != stream:
        require(stream == COMMON, "Unexpected practice stream")
        # Construct the reference on CPU to reproduce the CPU generator after
        # initialization. Module.to(cuda) must consume no random draws.
        ref, empty = initialized(stream, True, "cpu", mini)
        require(not empty.state and identity(ref) != initial and (mini or identity(ref) == INITIAL[COMMON]),
                "Invalid reference weights")
        del ref, empty
    return net, opt, dict(initial=initial, rng=rng_pins(device), fresh=predecessor is None)


def require_rng(device, reference):
    """Stop an initialization-only comparison on any random-state disagreement."""
    require(tuple(reference) == rng_pins(device), "Different random state")
