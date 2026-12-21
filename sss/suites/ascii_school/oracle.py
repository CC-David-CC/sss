"""Recompute labels from the question and scripted results before admission."""

import fnmatch
import json
import re

from .chat import text


def expected(row):
    k = row["skill"]
    items = row["items"]
    q = text(items[0])
    lines = q.splitlines()
    if k == "primer":
        index = int(re.findall(r"\d+", lines[0])[-1])
        return q.split("\n", 1)[1].split()[index - 1]
    if k == "copy":
        return lines[1]
    if k == "equal":
        return "yes" if lines[1] == lines[2] else "no"
    if k == "count":
        return str(lines[1].split().count(lines[0].split()[-1][:-1]))
    if k == "alphabet":
        return " ".join(sorted(lines[1].split()))
    if k == "math":
        a, b = map(int, re.findall(r"\d+", q))
        return str(a + b if "+" in q else a - b)
    if k == "story":
        a, b = map(int, re.findall(r"\d+", q))
        return str(a + b if " gets " in q else a - b)
    if k == "read":
        names = dict(re.findall(r"(\w+) has the (\w+)", q))
        return names[q.split()[-2]]
    if k == "repeat":
        seq = lines[1].split()
        return seq[len(seq) % len(set(seq))]
    if k == "wildcard":
        result = [v for v in lines[2].split() if fnmatch.fnmatchcase(v, lines[1])]
        assert len(result) == 1
        return result[0]
    if k == "prefix_suffix":
        tag = lines[0].split()[-1][:-1]
        result = [
            v
            for v in lines[1].split()
            if (v.startswith(tag) if "starts" in q else v.endswith(tag))
        ]
        assert len(result) == 1
        return result[0]
    if k == "variable":
        state = {}
        for line in lines[:-1]:
            key, _, val = line.split()
            state[key] = state.get(val, val)
        return state[lines[-1].split()[2]]
    if k == "list_item":
        return lines[1].split()[int(lines[0].split()[-1][:-1]) - 1]
    if k == "brackets":
        return "".join(dict(zip("([{", ")]}"))[c] for c in reversed(lines[1]))
    if k == "path_check":
        cur = q.split()[2][:-1]
        links = dict(re.findall(r"(\w+)->(\w+)", q))
        table = dict(re.findall(r"(\w+)=(\w+)", q))
        seen = set()
        while cur in links:
            if cur in seen:
                return "LOOP"
            seen.add(cur)
            cur = links[cur]
        return table.get(cur, "MISSING")
    if k == "revision":
        table = dict(re.findall(r"Box (\w+) is (\w+)", q))
        assert text(items[1]) == table[q.split()[-1][:-1]]
        edit = text(items[2]).split()
        table[edit[1]] = edit[3].strip(".")
        return table[edit[-2]]
    if k == "lookup":
        return dict(v.split("=", 1) for v in lines[1:])[q.split()[5][:-1]]
    if k == "needle":
        key = lines[-1].split()[1][:-1]
        records = [v.split("=", 1) for v in lines[1:-1] if v.strip()]
        data = dict(records)
        assert len(data) == len(records)
        assert any(sum(a != b for a, b in zip(key, s)) == 1 for s in data)
        return data.get(key, "MISSING")
    if k in ("tool_box", "tool_pair", "weather"):
        calls = [a for a in items if a["type"] == "function_call"]
        results = {
            a["call_id"]: json.loads(a["output"])
            for a in items
            if a["type"] == "function_call_output"
        }
        if not calls:
            return q.split()[3].rstrip(".")
        assert len(calls) == len(results)
        if k == "weather":
            for i, c in enumerate(calls):
                city = q.split(" in ")[1].split("?")[0] if not i else text(items[4])
                assert json.loads(c["arguments"]) == {"city": city}
                res = results[c["call_id"]]
                if "choices" in res:
                    w, e = res["choices"]
                    assert text(items[3]) == f"Which place do you mean, {w} or {e}?"
                    if len(items) == 4:
                        return text(items[3])
                    assert text(items[4]) in (w, e)
                else:
                    assert city == res["city"]
                    return str(res["c"]) + " C"
        names = [json.loads(c["arguments"])["label"] for c in calls]
        exclusion = re.fullmatch(
            r"Read box(?:es)? ([A-Z][0-9]) not ([A-Z][0-9])\. +Return the text\.", q
        )
        if exclusion:
            selected, ignored = exclusion.groups()
            assert k == "tool_box" and selected != ignored and names == [selected]
            return results[calls[0]["call_id"]]["value"]
        assert " and ".join(names) == q.split(".")[0].split(" ", 2)[2]
        return " ".join(results[c["call_id"]].get("value", "MISSING") for c in calls)
    raise ValueError(k)
