"""Regression checks for unconstrained decoding at the intervention boundary."""
import unittest
from unittest.mock import patch

import torch

from sss.suites.episodic_memory.lexicon import PAD
from sss.suites.episodic_memory.second_call import CALL, EXECUTE, STOP, cases, requests
from .episodic_memory import setup
from .second_call_probe import decode


class Fixed(torch.nn.Module):
    def __init__(self, shift=True):
        super().__init__()
        self.shift = shift

    def forward(self, data):
        y = torch.full((*data.shape, 256), -4.)
        y[:,:,CALL] = 0.
        if self.shift:
            y[:,:,EXECUTE] = torch.where(data == CALL, 1., -1.)
            y[:,:,STOP] = torch.where(data == PAD, 2., -1.)
        return y


class DecisionProbe(unittest.TestCase):
    def test_caps_and_padding(self):
        q = (((8,9),0), ((8,),75), ((8,)*249,0), ((CALL,),7))
        with torch.no_grad():
            result = decode(Fixed(), q, "cpu")
            self.assertEqual([result[x] for x in q],
                             [(CALL,EXECUTE),(CALL,EXECUTE),(CALL,),(EXECUTE,)])
            long = decode(Fixed(False), q, "cpu")
            self.assertEqual([len(long[x]) for x in q],[100,25,1,93])
            for bad in ((),(q[0],q[0])):
                with self.assertRaises(ValueError):
                    decode(Fixed(),bad,"cpu")
            with self.assertRaises(ValueError):
                decode(Fixed(),q,"cpu",width=9)
            with patch.object(Fixed,"forward",lambda _,x:torch.full((*x.shape,1),torch.nan)):
                with self.assertRaises(ValueError):
                    decode(Fixed(),q,"cpu")

    def test_real_policy_matches_direct_next_tokens(self):
        for arch in ("sequence", "packet"):
            net,_ = setup(arch,7701,"cpu",True)
            net.eval()
            queue = requests(tuple(cases(1)), "sql")[:5]
            result = decode(net, queue, "cpu")
            for item in queue:
                x, used = item
                words = result[item]
                self.assertLessEqual(len(words),min(100-used,250-len(x)))
                with torch.inference_mode():
                    check = net(torch.tensor([list(x)+list(words[:-1])]))[0,len(x)-1:].argmax(-1)
                self.assertEqual(words,tuple(check.tolist()))
                self.assertFalse(set(words[:-1]) & {EXECUTE,STOP})

    def test_requires_real_seal_and_reproduces_original_panels(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from sss.suites.episodic_memory.lexicon import WIDTH
        from .episodic_memory import run
        from .second_call_probe import endpoint

        class Fixture:
            receipts = [("test","test")]

            def __init__(self, folder, mode):
                import numpy as np
                from sss.suites.episodic_memory.game import lessons
                from sss.suites.episodic_memory.worlds import world
                from sss.suites.episodic_memory.lexicon import packed
                rows = [packed(t,mode) for t in lessons(world("practice",1))]
                self.data = np.array([r+[PAD]*(WIDTH-len(r)) for r in rows])

            def batch(self, i, repeat):
                return self.data[8*i:8*i+8]

        with TemporaryDirectory() as tmp, patch("sss_integration.episodic_memory.Stream",Fixture):
            root = Path(tmp)
            for arch,mode in (("packet","packet"),("sequence","compact")):
                folder = root/arch
                saved = run(None,folder,arch,mode,7701,"cpu",2,mini=True)
                k = saved["checkpoint"]
                actual = endpoint(folder,k,arch,mode,mini=True)
                self.assertEqual(actual["step"],2)
                self.assertEqual(actual["contrasts"]["n"],1)
                self.assertEqual(actual["checkpoint"],k)
                self.assertEqual(sum(r['n'] for r in actual['rows']),10)
                with self.assertRaises(ValueError):
                    endpoint(folder,k,arch,mode)  # A mini endpoint cannot stand in for the real one.
                with self.assertRaises(ValueError):
                    endpoint(folder,"0"*64,arch,mode,mini=True)
                with self.assertRaises(ValueError):
                    endpoint(folder,k,arch,"sql",mini=True)
                with self.assertRaises(ValueError):
                    endpoint(folder,k,"sequence" if arch=="packet" else "packet",mode,mini=True)
                with patch("sss_integration.episodic_probe.counts",return_value={}):
                    with self.assertRaises(ValueError):
                        endpoint(folder,k,arch,mode,mini=True)
                saved["rows"][0]["step"]=1
                (folder/"run.json").write_text(json.dumps(saved))
                with self.assertRaises(ValueError):
                    endpoint(folder,k,arch,mode,mini=True)
