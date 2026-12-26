from io import BytesIO
import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .structured_continuation import PREVIOUS, STEPS, check_split, host_copy, read_parent, restore
from .structured_delayed import optimizer
from .structured_extension import write_state
from .structured_smoke import restart, train
from .structured_teaching import Learner, batch


class Continued(unittest.TestCase):
    def test_both_split_frames_are_checked_before_replay(self):
        from unittest.mock import patch

        calls = panels(24, 24)["practice"]
        batches = [batch([g["original"] for g in calls[i:i+8]], "cpu") for i in (0, 8, 16)]
        load = torch.load
        for field in ("moments", "last_chunks", "settings", "weights", "rng"):
            def corrupt(*args, **kwargs):
                frame = load(*args, **kwargs)
                if "state" in frame and field == "moments":
                    next(iter(frame["state"].values()))["exp_avg"].zero_().add_(11)
                if "state" in frame and field == "last_chunks" and min(frame["state"]) >= 8:
                    frame["state"].pop(max(frame["state"]))
                if "state" in frame and field == "settings":
                    frame["param_groups"][0]["lr"] += .01
                if "net" in frame and field == "weights":
                    next(iter(frame["net"].values())).zero_().add_(11)
                if "cpu" in frame and field == "rng":
                    frame["cpu"][0] ^= 1
                return frame

            with self.subTest(field=field), torch.random.fork_rng(devices=[]):
                torch.manual_seed(7310)
                net = Learner(True, 32, 64, 4, 4)
                net.taught = False
                opt = optimizer(net)
                train(net, opt, batches[0])
                with patch.object(torch, "load", side_effect=corrupt), self.assertRaisesRegex(
                        ValueError, "Bad split snapshot"):
                    check_split(net, opt, batches[1:], "cpu")

    def test_repeat_parent_requires_two_exact_frames(self):
        net = Learner(True, 32, 64, 4, 4)
        net.taught = True
        buf = BytesIO()
        seal = write_state(net, optimizer(net), 0, {}, "cpu", buf)
        frame = buf.getvalue()
        for second in (b"", frame[:-1], frame+b"x", b"x"+frame[1:]):
            stream = BytesIO(frame+second)
            read_parent(stream, seal, last=False)
            with self.assertRaisesRegex(ValueError, "Changed archive"):
                read_parent(stream, seal, last=True)

    def test_repeat_parent_matches_legacy_and_rolls_back(self):
        calls = panels(24, 24)["practice"]
        batches = [batch([g["original"] for g in calls[i:i+8]], "cpu") for i in (0, 8, 16)]
        for name, cursor in (("continue", 1), ("full_ft", 769)):
            torch.manual_seed(7310)
            net = Learner(True, 32, 64, 4, 4)
            net.taught = name == "continue"
            opt = optimizer(net)
            train(net, opt, batches[0])
            buf = BytesIO()
            design = dict(branch=name)
            seal = write_state(net, opt, cursor, design, "cpu", buf)
            stream = BytesIO(buf.getvalue()*2)
            initial = host_copy((net.state_dict(), opt.state_dict(), torch.get_rng_state()))
            expected = restart(net, opt, batches[1:], "cpu")
            for data in batches[1:]:
                train(net, opt, data)
            final = host_copy((net.state_dict(), opt.state_dict(), torch.get_rng_state()))
            opt = restore(net, read_parent(stream, seal, last=False), design, cursor, "cpu")
            self.assertEqual(check_split(net, opt, batches[1:], "cpu"), expected)
            self.assertTrue(all(p.grad is None for p in net.parameters()))
            torch.rand(3)
            opt = restore(net, read_parent(stream, seal, last=True), design, cursor, "cpu")
            self.assertTrue(full_match(initial, (net.state_dict(), opt.state_dict(), torch.get_rng_state())))
            for data in batches[1:]:
                train(net, opt, data)
            self.assertTrue(full_match(final, (net.state_dict(), opt.state_dict(), torch.get_rng_state())))

    def test_a_second_split_with_nonempty_adam(self):
        calls = panels(24, 24)["practice"]
        batches = [batch([g["original"] for g in calls[i:i+8]], "cpu") for i in (0, 8, 16)]
        torch.manual_seed(7310)
        self.assertEqual(STEPS, tuple(range(PREVIOUS[-1]+6144, 147457, 6144)))
        for name, cursor in (("continue", 1), ("full_ft", 769)):
            design = dict(branch=name)
            net = Learner(True, 32, 64, 4, 4)
            net.taught = name == "continue"
            opt = optimizer(net)
            train(net, opt, batches[0])
            buf = BytesIO()
            write_state(net, opt, cursor, design, "cpu", buf)
            buf.seek(0)
            saved = torch.load(buf, map_location="cpu", weights_only=True)
            for data in batches[1:]:
                train(net, opt, data)
            other = Learner(True, 32, 64, 4, 4)
            resumed = restore(other, saved, design, cursor, "cpu")
            self.assertEqual(restart(other, resumed, batches[1:], "cpu")["model"], identity(net))
            for data in batches[1:]:
                train(other, resumed, data)
            self.assertEqual(identity(net), identity(other))
            self.assertTrue(full_match(opt.state_dict(), resumed.state_dict()))
            saved["next_example"] += 8
            with self.assertRaises(ValueError):
                restore(other, saved, design, cursor, "cpu")

    def test_device_rollback_keeps_independent_moments(self):
        from unittest.mock import patch
        from .structured_continuation import run

        with self.assertRaisesRegex(ValueError, "second verified frame"):
            run(None, None, None, None, None, None, None, device_rollback=True)
        calls = panels(24, 24)["practice"]
        batches = [batch([g["original"] for g in calls[i:i+8]], "cpu") for i in (0, 8)]
        for branch, cursor in (("continue", 1), ("full_ft", 769)):
            with self.subTest(branch=branch), torch.random.fork_rng(devices=[]):
                torch.manual_seed(7310)
                net = Learner(True, 32, 64, 4, 4)
                net.taught = branch == "continue"
                opt = optimizer(net)
                train(net, opt, batches[0])
                buf = BytesIO()
                head = dict(branch=branch)
                receipt = write_state(net, opt, cursor, head, "cpu", buf)
                data = buf.getvalue()
                train(net, opt, batches[1])
                expected = host_copy((net.state_dict(), opt.state_dict(), torch.get_rng_state()))
                with self.assertRaisesRegex(ValueError, "initial verification"):
                    read_parent(BytesIO(data), receipt, last=False, original_devices=True)
                with patch.object(torch, "load", wraps=torch.load) as load:
                    with self.assertRaisesRegex(ValueError, "Changed archive"):
                        read_parent(BytesIO(data[:-1]), receipt, last=True, original_devices=True)
                    load.assert_not_called()
                    state = read_parent(BytesIO(data), receipt, last=True, original_devices=True)
                    self.assertIsNone(load.call_args.kwargs["map_location"])
                snapshot = host_copy(state)
                opt = restore(net, state, head, cursor, "cpu", independent=True)
                train(net, opt, batches[1])
                self.assertTrue(full_match(expected, (net.state_dict(), opt.state_dict(), torch.get_rng_state())))
                self.assertTrue(full_match(snapshot, state))
