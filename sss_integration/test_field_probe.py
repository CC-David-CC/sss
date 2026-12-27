"""An external oracle, a text-only shortcut, a constant and a real untrained mini reader."""

from unittest import TestCase
from unittest.mock import patch

from sss.suites.episodic_memory.field_practice import changed_groups, groups
from sss.suites.episodic_memory.lexicon import IDS, LABEL, packed
from sss.suites.episodic_memory.second_call import ANSWER, EXECUTE, STOP

from .episodic_memory import setup
from .episodic_probe import panels
from .field_probe import flattened, free, interact, isolated, outside, prefix_counts


def oracle(items, only_text=False):
    """Pre-record only distinct policy inputs and verify that no label leaks."""
    book = {}
    for _, trace in items:
        text = packed(trace, "compact")
        result = []
        context = []
        for x in text:
            if x >= LABEL:
                result.append(x - LABEL)
                if result[-1] in (STOP, EXECUTE):
                    key = tuple(context)
                    if book.setdefault(key, tuple(result)) != tuple(result):
                        raise ValueError("Ambiguous oracle")
                    context.extend(result)
                    result.clear()
            else:
                context.append(x)

    def emit(net, queue, device):
        out = {}
        for key in queue:
            q, spent = key
            if max(q) >= LABEL:
                raise ValueError("Label in input")
            if only_text and IDS["actor"] in q:
                i = q.index(IDS["then"]) + 2
                q = (*q[:i], IDS["text"], *q[i + 1 :])
            out[key] = book.get(q, (ANSWER, STOP))
            if not only_text and q not in book and IDS["<hidden>"] not in q:
                raise ValueError("Unexpected clean prompt")
        return out

    return emit


class FieldProbes(TestCase):
    def test_full_solution_and_blinding(self):
        for bank in (list(groups(n=4)), list(changed_groups(4))):
            with patch(__package__ + ".field_probe.decode", oracle(flattened(bank))):
                result = free(None, bank, "compact", "cpu")
                self.assertEqual(result["exact"]["strict"], 4)
                self.assertEqual(result["counts"]["queries"], 32)
        bank = list(groups(n=4))
        with patch(__package__ + ".field_probe.decode", oracle(flattened(bank))):
            isolated_scores = isolated(None, bank, "compact", "cpu")
            self.assertEqual(isolated_scores["given"]["call"]["strict"], 4)
            for control in ("hidden_field", "hidden_id"):
                self.assertEqual(isolated_scores[control]["call"]["strict"], 0)

    def test_always_fetch_text(self):
        bank = list(groups(n=4))
        with patch(__package__ + ".field_probe.decode", oracle(flattened(bank), True)):
            result = free(None, bank, "compact", "cpu")
            self.assertEqual(result["first"]["strict"], 4)
            self.assertEqual(result["exact"]["text"], 4)
            self.assertEqual(result["exact"]["strict"], 0)
            obs = isolated(None, bank, "compact", "cpu")["given"]
            self.assertEqual(obs["id"]["strict"], 4)
            self.assertEqual(obs["text_for_actor"], 8)
            self.assertEqual(obs["call"]["strict"], 0)

    def test_untaught_branches(self):
        items = panels()["composition"]
        with patch(__package__ + ".field_probe.decode", oracle(items)):
            got = outside(None, items, "compact", "cpu")
        self.assertEqual(
            {k: v["exact"] for k, v in got.items()},
            dict(
                follow_actor=8,
                grandparent=8,
                follow_parent=8,
                recover_actor_empty=5,
                recover_actor_nonempty=3,
            ),
        )

    def test_premature_answer(self):
        items = flattened(groups(n=3))

        def early(net, queue, device):
            return {key: (ANSWER, STOP) for key in queue}

        with patch(__package__ + ".field_probe.decode", early):
            result = interact(None, items, "compact", "cpu")
        self.assertEqual(len(result), 12)
        self.assertTrue(all(x["premature"] and not x["queries"] and not x["exact"] for x in result))

    def test_mini(self):
        net, _ = setup("packet", 7701, "cpu", mini=True)
        net.eval()
        bank = list(groups(n=1))
        self.assertEqual(prefix_counts(net, bank, "compact", "cpu")["first"]["n"], 1)
        self.assertEqual(free(net, bank, "compact", "cpu")["counts"]["n"], 4)
        self.assertEqual(isolated(net, bank, "compact", "cpu")["given"]["call"]["n"], 1)
