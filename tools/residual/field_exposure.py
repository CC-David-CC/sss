"""Count training opportunities and accidental matches without retaining episodes."""

from collections import Counter

from sss.suites.episodic_memory.field_practice import ARMS, UPDATES, blocks


def exposures(updates=UPDATES):
    totals = {k: Counter() for k in ARMS}
    for batch in blocks(updates):
        for arm, episodes in batch.items():
            c = totals[arm]
            c["examples"] += len(episodes)
            for t in episodes:
                if len(t.steps) == 2:
                    key = t.steps[0][0].op + "-" + t.steps[1][0].op
                    c[key] += 1
            if arm == "ordinary":
                continue
            a, b = episodes[-2:]
            same = (a.schema, a.task.arg) == (b.schema, b.task.arg)
            c["same_question_key"] += int(same)
            c["same_key_and_result"] += int(same and a.steps[0] == b.steps[0])
    return {k: dict(v) for k, v in totals.items()}


if __name__ == "__main__":
    import json

    print(json.dumps(exposures(), sort_keys=True))
