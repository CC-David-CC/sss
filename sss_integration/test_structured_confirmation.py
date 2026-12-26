import unittest

from sss.records import digest
from sss.suites.ascii_school.structured_schedule import indices, STEPS
from .structured_confirmation import PRACTICE, untouched, verify


class Confirmation(unittest.TestCase):
    def test_complete_blocks(self):
        used = list(range(24))+list(range(48, 120))
        self.assertEqual(untouched(used), list(range(24, 48))+list(range(120, 192)))
        for bad in (used[1:], used[1:]+[125], used[1:]+[768]):
            with self.assertRaises(ValueError):
                untouched(bad)

    def test_endpoint_identity(self):
        design = dict(cell="packet_on", seed=7311, mode="repeat", fork="main",
                      initial="start", validation="panel", order=digest(indices(7311, False)),
                      parameters=30451712, practice=PRACTICE)
        rows = [dict(step=t, model="end" if t else "start") for t in STEPS]
        report = dict(design=design, rows=rows, restart=dict(step=2))
        state = dict(run=report, design=design, cursor=12288, model="end",
                     opt=dict(state={0: dict(step=12288)}))
        args = report, 7311, "packet_on", "repeat", "panel"
        verify(state, *args)
        for update in (dict(model="wrong"), dict(cursor=9216), dict(opt=dict(state={})),
                       dict(design=dict(design, fork="answer_keep"))):
            with self.assertRaises(ValueError):
                verify(dict(state, **update), *args)
