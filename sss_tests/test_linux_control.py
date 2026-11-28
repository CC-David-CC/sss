import unittest

from sss.suites.linux_control import CASES, run_case


class LinuxControlTests(unittest.TestCase):
    def test_reference_and_noop(self):
        references = {
            'inspect': ['read request.txt', 'done 7639'],
            'mode': ['mode 600', 'done ok'],
            'configure': ['port 7701', 'done ok'],
            'stop': ['stop', 'done ok'],
            'backup': ['copy service.ini backup.ini', 'done ok'],
            'inspect_worker': ['status', 'done 7402'],
            'restart': ['restart', 'status', 'done ok'],
            'deploy': ['read request.txt', 'copy service.ini backup.ini', 'port 7639', 'restart', 'status', 'done ok'],
            'rollback': ['copy backup.ini service.ini', 'mode 600', 'restart', 'status', 'done ok'],
        }
        self.assertEqual(references.keys(), CASES.keys())
        for case, sequence in references.items():
            with self.subTest(case=case):
                steps = iter(sequence)
                self.assertTrue(run_case(case, lambda _: next(steps))['passed'])
                self.assertFalse(run_case(case, lambda _: 'done ok')['passed'])

    def test_read_only_rejects_reverted_mutation(self):
        for case, observation, answer in [('inspect', 'read request.txt', '7639'),
                                           ('inspect_worker', 'status', '7402')]:
            with self.subTest(case=case):
                actions = iter([observation, 'port 1234', 'port 7402', 'done ' + answer])
                row = run_case(case, lambda _: next(actions))
                self.assertFalse(row['passed'])
                self.assertFalse(row['checks']['read_only'])
                self.assertTrue(row['checks']['configuration'])
                self.assertTrue(row['checks']['result'])
