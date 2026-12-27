"""Which words and commands in the diagnostic actually occurred in compact practice?"""

import argparse
import json
from pathlib import Path

from sss.suites.episodic_memory.field_wording import PANELS, bank, check, markers
from sss.suites.episodic_memory.lexicon import IDS, LEX, units
from .field_coverage import continuation, prefix
from .field_report import STREAM


def inspect(index, panels):
    start = IDS["."]
    def question(text):
        return text[text.index(start)+1:]

    seen = {question(text) for text in index.questions}
    words = set().union(*seen)
    verbs = {text[0] for text in seen}
    inventory = {}
    for key in PANELS:
        traces = [t for g in panels[key] for _, t in g]
        q = [units(t.task.prompt) for t in traces]
        stems = [question(x) for x in q]
        calls = [markers(t, 0, t.schema)[1:-1] for t in traces]
        novel = set().union(*stems) - words
        inventory[key] = dict(
            n=len(q), exact=sum(text in index.questions for text in q),
            same_body=sum(text in seen for text in stems),
            known_verb=sum(text[0] in verbs for text in stems),
            outside_body=sorted(LEX[t] for t in novel),
            unseen_in_practice=sorted(LEX[t] for t in set().union(*q) - index.tokens),
            first=sum(c in index.calls for c in calls),
            unseen_first=sorted(LEX[t] for t in set().union(*calls) - index.tokens),
        )
    return inventory


def audit(folder):
    panels = bank()
    base, digests = prefix()
    out = {"parents": digests, "base": inspect(base, panels)}
    for name, pin in STREAM.items():
        out[name] = inspect(continuation(base, folder/name, pin), panels)
    check(out["apart"] == out["together"], "Targeted practice sets disagree")
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    print(json.dumps(audit(p.parse_args().folder), ensure_ascii=False, indent=2, sort_keys=True))
