import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_extension import EXTENSIONS, PARENTS, continued
from sss.suites.ascii_school.reader_substeps import SEEDS, batches
from tools.residual.reader_substeps_trajectories import cohort


class StagedExtension(unittest.TestCase):
    def test_match_every_parent_and_order(self):
        self.assertEqual(EXTENSIONS, (61440, 73728))
        self.assertEqual(tuple(PARENTS), SEEDS)
        for seed, runs in cohort("packet", "staged").items():
            a, b = (continued(seed, end) for end in EXTENSIONS)
            self.assertEqual(PARENTS[seed], runs[-1]["sha256"])
            self.assertEqual(digest(a[:49152]), runs[-1]["design"]["order"])
            self.assertEqual(a, b[:61440])
            self.assertEqual(b[24576:], batches(seed, "direct", 49152))
            self.assertEqual(len(b), 73728)

    def test_no_new_seed_or_unregistered_horizon(self):
        for args in ((7611, 61440), (7612, 49152), (7613, 86016)):
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                continued(*args)

    def test_reject_wrong_roots_and_labels(self):
        from tools.residual.reader_substeps_compare import verify

        def trial(start, **kwargs):
            return dict(design=dict(seed=7612, start=start, arch="packet", schedule="staged", **kwargs),
                        archive={}, rows=[])

        parent = dict(sha256="wrong", design=dict(parent="wrong"))
        for start in (49152, 61440):
            with self.assertRaisesRegex(ValueError, "Changed anchor"):
                verify(trial(start), parent, extension=True)
            with self.assertRaisesRegex(ValueError, "Unregistered block"):
                verify(trial(start), parent)
        with self.assertRaisesRegex(ValueError, "Unregistered continuation"):
            verify(trial(36864), parent, extension=True)
