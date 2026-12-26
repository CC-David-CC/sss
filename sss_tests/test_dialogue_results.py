import unittest
from copy import deepcopy
from xml.etree import ElementTree

from sss.records import file_sha256
from tools.residual.dialogue_audit import ROOT, audit, verify
from tools.residual.dialogue_plot import comparison, curves


class DialogueResult(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit()

    def test_reported_groups_and_figures(self):
        self.assertEqual(file_sha256(ROOT/"measures.json"),
                         "137509f5bb07b37ae8b8a61755ef15e8d537cb48c50850422c05b208a85e8cfc")
        for arch, counts in (("sequence", (36, 7, 0, 40, 0)), ("packet", (38, 1, 4, 35, 14))):
            arms = self.data["moves"][arch]
            last = arms["early"][-1]
            self.assertEqual(last["answer"]["groups"], counts[0])
            self.assertEqual(last["answer"]["since_switch"]["kept"], counts[1])
            self.assertEqual(last["why"]["items"], 0)
            self.assertEqual([arms[k][-1]["answer"]["groups"] for k in ("never", "always", "late")],
                             list(counts[2:]))
            self.assertTrue(all(v[-1]["joint"]["groups"] == 0 for v in arms.values()))
        for file, render in (("retention.svg", curves), ("schedules.svg", comparison)):
            svg = render(self.data)
            self.assertEqual((ROOT/file).read_text(), svg)
            self.assertTrue(ElementTree.fromstring(svg).tag.endswith("svg"))

    def test_invalid_controls_and_retention(self):
        data = deepcopy(self.data)
        end = data["moves"]["sequence"]["early"][-1]
        end["controls"]["no_facts"][0] = 1
        with self.assertRaisesRegex(ValueError, "control"):
            verify(data)
        end["controls"]["no_facts"][0] = 0
        end["answer"]["since_switch"]["kept"] -= 1
        with self.assertRaisesRegex(ValueError, "transitions"):
            verify(data)
