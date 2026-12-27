"""An architectural test on untrained networks. No effect-size or learning claim."""

import unittest
import torch

from sss.suites.ascii_school.reader_visibility import cases, Contrast, Request
from .reader_compose import Composer, encode


def examples():
    """One contrast per program, with the queried row physically first."""
    selected = {}
    for group in cases(0):
        r = group.requests[0]
        if len(group.requests) > len(selected.get(r.ops, ())):
            selected[r.ops] = group.requests
    result = []
    for requests in selected.values():
        index = requests[0].trace()[0]
        moved = tuple(Request(r.table[index:] + r.table[:index], r.key, r.ops) for r in requests)
        group = Contrast(moved).check()
        if len(requests) < 2:
            raise ValueError("Need changed second targets")
        result.append(group)
    return result


@torch.inference_mode()
def probe(model, group):
    """Check identical positions at identical batch shape, without supplying a target."""
    fixed = list(group.fixed())
    reference = None
    picks = []
    changed = [0, 0, 0, 0]
    for r in group.requests:
        x, op, *_ = encode([r], "cpu")
        stages = model(x, op)
        _, trace, attention, states = stages[2]
        picks.append(int(trace[0, :, 2].argmax()))
        # Block six predicts the second position. Stack all 4 auxiliary readings too.
        current = (torch.stack([s[1][0, fixed] for s in stages]),
                   states[0, [5 + 4 * i for i in fixed]], attention[0, fixed], states[0, 98])
        if reference is None:
            reference = current
        else:
            for i, (a, b) in enumerate(zip(reference, current, strict=True)):
                if not torch.isfinite(a).all() or not torch.isfinite(b).all():
                    raise ValueError("Non-finite score")
                changed[i] += int(not torch.equal(a, b))
    return dict(**group.score(picks), trace_changes=changed[0], row_changes=changed[1],
                route_changes=changed[2], prompt_changes=changed[3])


class Visibility(unittest.TestCase):
    def test_packet_and_sequence(self):
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(7716)
            packet = Composer(True, 32, 64, 4, 8).double().eval()
            seq = Composer(False, 32, 64, 4, 8).double().eval()
            seq.load_state_dict(packet.state_dict())
            for group in examples():
                with self.subTest(program=group.requests[0].ops):
                    v = probe(packet, group)
                    self.assertLessEqual(v["correct"], 1)
                    self.assertEqual(v["trace_changes"], 0)
                    self.assertEqual(v["row_changes"], 0)
                    self.assertGreater(v["route_changes"], 0)
                    self.assertGreater(v["prompt_changes"], 0)
                    control = probe(seq, group)
                    self.assertGreater(control["trace_changes"], 0)
                    self.assertGreater(control["row_changes"], 0)
