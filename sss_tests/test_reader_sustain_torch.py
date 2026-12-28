"""Exercise the reminder and withdrawal steps on small practice-only models."""

from copy import deepcopy
from importlib.util import find_spec
import unittest

from sss.suites.ascii_school.reader_prevention import rehearsal
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_sustain import ANCHOR, ARMS, WITHDRAW


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Steps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from sss.suites.ascii_school.reader_compose import training
        from sss_integration.reader_sustain import encode, initialized, take, update
        from sss_integration.structured_horizon import snapshot
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        cls.addClassCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        data = panels()
        cls.fields = {}
        for k, bank in rehearsal(7612, data["practice"]).items():
            cls.fields[k] = tuple(torch.tensor([[pair[j] for pair in batch] for batch in bank])
                                  for j in (0, 1))
        cls.net, cls.opt = initialized(7612, True, "cpu", True)
        cls.bank = encode(training(data)[:144], "cpu")
        cls.ids = torch.arange(144).view(-1, 8)
        update(cls.net, cls.opt, take(cls.bank, cls.ids[-1]), "both")
        cls.original = deepcopy(snapshot(cls.net, cls.opt, {}, {"rows": [{"step": 1}]}, "cpu"))

    def test_sixteen_updates_and_restart(self):
        from sss_integration.reader_prevention import practice
        from sss_integration.reader_sustain import advance, identity, records, restart, restore, take
        from sss_integration.dnpa_regularization import full_match
        net, opt = self.net, self.opt
        for name in ARMS:
            bank = self.fields["swap" if name == "swap" else "target"]
            restore(net, opt, self.original, "cpu")
            proof = restart(net, opt, self.bank, self.ids, bank, name, "cpu", self.original)
            old, new = [], []
            for i in range(16):
                new.append(advance(net, opt, take(self.bank, self.ids[i]), bank, name, i+1))
                if i == 1:
                    self.assertEqual(proof["model"], identity(net))
            measured = deepcopy((net.state_dict(), opt.state_dict()))
            restore(net, opt, self.original, "cpu")
            side = list(zip(*bank, strict=True))
            for i in range(16):
                old.append(practice(net, opt, take(self.bank, self.ids[i]), side, ANCHOR[name], i+1))
            self.assertEqual(records(new), records(old))
            self.assertTrue(full_match(measured, (net.state_dict(), opt.state_dict())))

    def test_last_reminder_and_withdrawal(self):
        from sss_integration.reader_sustain import advance, identity, restore, take, update
        from sss_integration.dnpa_regularization import full_match
        net, opt = self.net, self.opt
        batch = take(self.bank, self.ids[0])
        results = set()
        for name in ARMS:
            restore(net, opt, self.original, "cpu")
            x, y = self.fields["swap" if name == "swap" else "target"]
            last = tuple(v.repeat(WITHDRAW//16, 1, 1) for v in (x, y))
            _, loss, flag = advance(net, opt, batch, last, name, WITHDRAW)
            self.assertEqual(flag, name != "sham")
            self.assertIsNotNone(loss)
            results.add(identity(net))
            step = deepcopy((net.state_dict(), opt.state_dict()))
            _, loss, flag = advance(net, opt, batch, None, name, WITHDRAW+1)
            self.assertEqual((loss, flag), (None, False))
            measured = deepcopy((net.state_dict(), opt.state_dict()))
            net.load_state_dict(step[0])
            opt.load_state_dict(step[1])
            update(net, opt, batch, "answer")
            self.assertTrue(full_match(measured, (net.state_dict(), opt.state_dict())))
        self.assertEqual(len(results), 3)

    def test_membership_layout(self):
        import torch
        from sss_integration.reader_sustain import METRICS, OFFSETS, SPLITS, pack
        from tools.residual.reader_sustain_join import binding, unpack
        histories = {t: {p: {m: torch.arange(96) < (i+1)*2+j for m in METRICS}
                         for j, p in enumerate(SPLITS)} for i, t in enumerate(OFFSETS)}
        raw = pack(histories)
        grid = unpack({}, "target", raw, binding({}, "target", raw))
        for (t, p, m), value in grid.items():
            self.assertEqual(list(value), histories[t][p][m].tolist())
