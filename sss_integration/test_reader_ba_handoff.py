"""Exercise all 24 next-batch paths with miniature readers, never study checkpoints."""

from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_ba_long import ARMS, SEEDS, indices
from sss.suites.ascii_school.reader_compose import training
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_ba_handoff import assignment, inspect
from .reader_ba_long import restart
from .reader_compose import Composer, encode, take
from .reader_ordered import update
from .structured_delayed import optimizer


class Handoff(unittest.TestCase):
    def test_partial_block_never_authorizes_next_rotation(self):
        from sss.suites.ascii_school.reader_ba_long import REFERENCE
        with patch("sss_integration.reader_ba_handoff.file_sha256", return_value=REFERENCE), \
                patch("sss_integration.reader_ba_handoff.load", side_effect=[list(range(24)), list(range(6))]), \
                patch("sss_integration.reader_ba_handoff.audit"):
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                inspect(Path("."), Path("anchor"), [Path("partial")])

    def test_all_boundary_batches_and_nonempty_adam(self):
        bank = encode(training(tables()), "cpu")
        for start, probes, position in (
            (12288, [15360, 18432, 21504, 24576], (42, 1536)),
            (24576, [27648, 30720, 33792, 36864], (85, 768)),
            (36864, [39936, 43008, 46080, 49152], (128, 0)),
        ):
            with self.subTest(boundary=start):
                self.assertEqual(divmod(8*start, 2304), position)
                self.check_boundary(bank, start, probes)

    def check_boundary(self, bank, start, probes):
        plan = assignment(start)
        self.assertEqual(set(plan), {(s, a) for s in SEEDS for a in ARMS})
        self.assertEqual(list(plan)[1], (7613, "packet_trace"))
        self.assertEqual(list(plan)[4], (7613, "sequence_trace"))
        for seed in SEEDS:
            ids = indices(seed, probes[-1])[8*(start-1):8*(start+2)]
            self.assertEqual(ids[:8], indices(seed, start)[-8:])
            last, first, second = [take(bank, b) for b in torch.tensor(ids).view(3, 8)]
            for cell in ARMS:
                with self.subTest(seed=seed, cell=cell), torch.random.fork_rng(devices=[]):
                    cfg = plan[seed, cell]
                    self.assertEqual(cfg["next_two"], digest(ids[8:]))
                    self.assertEqual(cfg["probes"], probes)
                    torch.manual_seed(seed)
                    arch, signal = cell.split("_")
                    net = Composer(arch == "packet", 32, 64, 4, 8)
                    opt = optimizer(net)
                    update(net, opt, last, signal)
                    saved = deepcopy((net.state_dict(), opt.state_dict(), torch.get_rng_state()))
                    proof = restart(net, opt, [first, second], signal, "cpu", advance=update)
                    self.assertTrue(full_match(saved, (net.state_dict(), opt.state_dict(), torch.get_rng_state())))
                    update(net, opt, first, signal)
                    update(net, opt, second, signal)
                    self.assertEqual(identity(net), proof["model"])
                    self.assertTrue(all(int(v["step"]) == 3 for v in opt.state.values()))
