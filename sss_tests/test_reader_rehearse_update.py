"""Real CPU AdamW equivalence, withdrawal and resume on practice-only mini readers."""

from copy import deepcopy
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.suites.ascii_school.reader_rehearse import ARMS, PERIOD, START, WITHDRAW
from sss.suites.ascii_school.reader_substeps import panels


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Updates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss.suites.ascii_school.reader_compose import training
        from sss.suites.ascii_school.reader_prevention import rehearsal
        from sss_integration.reader_sustain import encode, initialized, take, update
        from sss_integration.structured_horizon import snapshot
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        data = panels()
        cls.fields = {}
        for k, bank in rehearsal(7612, data["practice"]).items():
            cls.fields[k] = tuple(torch.tensor([[pair[j] for pair in batch] for batch in bank])
                                  .repeat(PERIOD//16, 1, 1) for j in (0, 1))
        net, opt = initialized(7612, True, "cpu", True)
        cls.bank = encode(training(data)[:144], "cpu")
        cls.ids = torch.arange(144).view(-1, 8)
        update(net, opt, take(cls.bank, cls.ids[-1]), "both")
        cls.original = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 1}]}, "cpu"))

    def setUp(self):
        from sss_integration.reader_ba_long import restore
        from sss_integration.reader_substeps import initialized
        self.net, self.opt = initialized(7612, True, "cpu", True)
        restore(self.net, self.opt, self.original, "cpu")

    def test_sham_and_actual_restarts(self):
        from sss_integration.reader_rehearse_update import advance, restart
        from sss_integration.reader_sustain import identity, restore, take, update
        from sss_integration.dnpa_regularization import full_match
        net, opt = self.net, self.opt
        for i in range(2):
            update(net, opt, take(self.bank, self.ids[i]), "both")
        expected = deepcopy((net.state_dict(), opt.state_dict()))
        results = set()
        for arm in ARMS:
            field = self.fields["swap" if arm == "swap" else "target"]
            restore(net, opt, self.original, "cpu")
            proof = restart(net, opt, self.bank, self.ids, field, arm, "cpu", self.original)
            for t in (1, 2):
                _, loss, active = advance(net, opt, take(self.bank, self.ids[t-1]), field, arm, t)
                self.assertGreater(float(loss), 0)
                self.assertEqual(active, arm != "sham")
            self.assertEqual(identity(net), proof["model"])
            self.assertEqual(full_match((net.state_dict(), opt.state_dict()), expected), arm == "sham")
            results.add(proof["model"])
        self.assertEqual(len(results), 3)

    def test_sealed_checkpoint_and_withdrawal(self):
        import torch
        from sss_integration.reader_sustain import identity, take, update
        from sss_integration.reader_rehearse_state import save, load
        from sss_integration.reader_rehearse_update import advance
        from sss_integration.dnpa_regularization import full_match
        net, opt = self.net, self.opt
        batch = take(self.bank, self.ids[0])
        # Synthetic clock close to withdrawal. No claim of having trained this many updates.
        for state in opt.state.values():
            state["step"].fill_(START+WITHDRAW-1)
        _, loss, active = advance(net, opt, batch, self.fields["target"], "target", WITHDRAW)
        self.assertTrue(active and loss is not None)
        row = dict(step=START+WITHDRAW, offset=WITHDRAW, model=identity(net))
        pins = dict(seed=7612, prefix="practice-only")
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            if Path("/dev/shm") not in directory.parents:
                self.skipTest("Requires guarded temporary RAM staging")
            receipt = save(net, opt, "cpu", pins, "target", row, directory)
            with self.assertRaises(ValueError):
                save(net, opt, "cpu", pins, "target", row, directory)
            expected = update(net, opt, batch, "both")
            state = deepcopy((net.state_dict(), opt.state_dict(), torch.get_rng_state()))
            torch.rand(7)
            with (directory/"step-73728.pt").open("rb") as stream:
                for name, record in (("swap", receipt), ("target", dict(receipt, sha256="0"*64))):
                    with self.assertRaises(ValueError):
                        load(net, opt, "cpu", pins, name, record, stream)
                load(net, opt, "cpu", pins, "target", receipt, stream)
            measured, loss, active = advance(net, opt, batch, None, "target", WITHDRAW+1)
            self.assertEqual((loss, active), (None, False))
            self.assertTrue(torch.equal(expected, measured))
            self.assertTrue(full_match((net.state_dict(), opt.state_dict(), torch.get_rng_state()), state))
