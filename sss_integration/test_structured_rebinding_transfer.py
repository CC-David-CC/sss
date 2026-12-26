from hashlib import sha256
from io import BytesIO
import unittest

import torch

from sss.suites.ascii_school.structured_rebinding_transfer import transfer
from .structured_rebinding_transfer import END, Learner, evaluate, identity, restore


class Frozen(unittest.TestCase):
    def test_verify_before_restore(self):
        torch.manual_seed(718)
        net = Learner(True, 32, 64, 4, 4)
        design = dict(branch="full_ft", intervention="order")
        pin = identity(net)
        counters = {i: dict(step=END-768) for i, _ in enumerate(net.parameters())}
        state = dict(design=design, cursor=END, next_example=END*8, taught=False, model=pin,
                     opt=dict(state=counters), net=net.state_dict())
        for changes in ({}, dict(cursor=0), dict(taught=True), dict(opt=dict(state={})),
                        dict(design=dict(design, intervention="joint")), dict(model="wrong")):
            buf = BytesIO()
            torch.save(dict(state, **changes), buf)
            data = buf.getvalue()
            receipt = dict(cursor=END, model=pin, sha256=sha256(data).hexdigest(), size=len(data))
            run = dict(design, receipt=receipt, rows=[dict(model=pin)], milestones={})
            if not changes:
                restore(net, data, run)
            else:
                with self.assertRaises(ValueError):
                    restore(net, data, run)
            with self.assertRaises(ValueError):
                restore(net, data[:-1], run)

    def test_full_panel_no_updates(self):
        net = Learner(True, 32, 64, 4, 8).eval()
        pin = identity(net)
        groups = transfer()
        with self.assertRaises(ValueError):
            evaluate(net, groups[::-1], "cpu")
        result = evaluate(net, groups, "cpu")
        self.assertEqual(result["model"], pin)
        self.assertEqual(result["single"]["controls"]["oracle"]["groups"], 96)
        from tools.residual.reader_chain import check_execution
        from tools.residual.structured_rebinding_transfer import single
        single({k: v for k, v in result["single"].items() if k not in ("groups", "correct")})
        for block in result["blocks"]:
            check_execution(block, 2304)
            self.assertEqual(block["one"]["calls"], 2304)
            self.assertEqual([r["depth"] for r in block["rows"]], [1, 2, 3, 4, 8])
            self.assertEqual(block["rows"][-1]["controls"]["solver"]["strict"], 576)
