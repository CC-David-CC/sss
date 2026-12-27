"""Offline report of rule selection using two scores from a frozen reader."""

import argparse
from functools import lru_cache
import json
from math import isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_context_choice import MODES, PANELS, PINS, SCHEMA, VIEWS
from sss.suites.ascii_school.reader_context_cues import TABLES, bank, design
from .reader_context_depth_report import validate
from .reader_context_report import check, finite

ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired/substeps"
N = TABLES
METRICS = "rule answer margin both ties stopped".split()
PAIR = ("uv", "uw", "vw")


@lru_cache(maxsize=1)
def trials():
    return design(7612, "explicit", [], bank())["trials"]


def events(count):
    """All eight cells of the U, V, W contingency table must be possible."""
    check(set(count) == {*VIEWS, *PAIR, "uvw"} and
          all(type(v) is int and 0 <= v <= N for v in count.values()), "Invalid views")
    triple = count["uvw"]
    pairs = {p: count[p]-triple for p in PAIR}
    singles = [count[v]-triple-sum(k for p, k in pairs.items() if v in p) for v in VIEWS]
    check(min(*singles, *pairs.values()) >= 0 and
          sum(singles)+sum(pairs.values())+triple <= N, "Impossible intersection")


def changes(t, start, end):
    check(set(t) == {"gained", "lost", "kept", "neither"} and
          all(type(v) is int and 0 <= v <= N for v in t.values()) and
          t["lost"]+t["kept"] == start and t["gained"]+t["kept"] == end and
          sum(t.values()) == N, "Wrong paired change")


def check_panel(panel, supplied):
    check(set(panel) == set(MODES), "Missing demonstration condition")
    for mode in MODES:
        r = panel[mode]
        n = int(mode) if mode.isdigit() else (0 if mode == "missing" else 7)
        keys = {*METRICS, "seconds", "score_queries", "final_queries"}
        if mode != "0":
            keys.add("previous")
            before = str(n-1) if mode.isdigit() else "7"
            changes(r["previous"], panel[before]["answer"]["uvw"], r["answer"]["uvw"])
        if mode not in ("0", "1"):
            keys.add("one")
            changes(r["one"], panel["1"]["answer"]["uvw"], r["answer"]["uvw"])
        check(set(r) == keys and finite(r["seconds"]) and r["seconds"] > 0 and
              all(type(r[k]) is int and 0 <= r[k] <= 3*N for k in ("both", "ties", "stopped")) and
              type(r["score_queries"]) is type(r["final_queries"]) is int and
              r["score_queries"] == 6*n*N and r["final_queries"] == 3*N, "Wrong costs or fields")
        check(set(r["margin"]) == set(VIEWS) and all(type(v) in (int, float) and isfinite(v)
              for v in r["margin"].values()), "Invalid competing scores")
        a, b = r["answer"], r["rule"]
        events(a)
        events(b)
        check(sum(a[k] for k in VIEWS) <= r["stopped"] and
              max(a["uvw"], supplied["uvw"])+b["uvw"]-N <= r["both"] <=
              min(a["uvw"], b["uvw"], supplied["uvw"]), "Rule or stop cannot explain result")
        if n == 0:
            check(r["ties"] == 3*N and all(v == 0 for v in r["margin"].values()) and
                  b["u"] == b["vw"] == N//2 and b["v"] == b["w"] == N//2 and
                  b["uv"] == b["uw"] == a["uv"] == a["uw"] == 0 and a["v"] == a["w"] == a["vw"],
                  "Unobserved instruction identified")
        if mode in ("reverse", "missing"):
            same = panel["7" if mode == "reverse" else "0"]
            check(all(r[k] == same[k] for k in METRICS), "Control identity failed")
        if mode == "reverse":
            check(not (r["previous"]["gained"] or r["previous"]["lost"]), "Changed example order")


def check_run(r):
    check(set(r) == {"schema", "seed", "checkpoint", "model", "parent", "trials", "runtime_s",
                     "peak_B", "panels", "supplied", "supplied_s", "score_queries", "final_queries"}
          and r["schema"] == SCHEMA and type(r["seed"]) is int and r["seed"] in PINS,
          "Unknown experiment")
    seed = r["seed"]
    path = ROOT/"depth-rtx-12288"/f"{seed}-grouped-single.json"
    parent = json.loads(path.read_text())
    check(validate(parent) == (seed, "grouped-single") and digest(parent) == r["parent"] and
          r["checkpoint"] == PINS[seed] == parent["checkpoint"] and
          r["model"] == parent["rows"][-1]["model"] and r["trials"] == trials(), "Wrong evidence")
    events(r["supplied"])
    check(set(r["panels"]) == set(PANELS) and
          r["supplied"]["v"] == r["supplied"]["w"] == r["supplied"]["vw"] and
          r["supplied"]["uv"] == r["supplied"]["uw"] == r["supplied"]["uvw"],
          "Inconsistent labeled reference")
    for panel in r["panels"].values():
        check_panel(panel, r["supplied"])
    for name in ("0", "missing"):
        check(all(r["panels"]["same"][name][k] == r["panels"]["other"][name][k]
                  for k in METRICS), "Different target with no evidence")
    total = sum(x["seconds"] for p in r["panels"].values() for x in p.values())
    check(type(r["peak_B"]) is int and r["peak_B"] > 0 and
          type(r["score_queries"]) is type(r["final_queries"]) is int and
          r["score_queries"] == 24192 and r["final_queries"] == 3312 and
          finite(r["supplied_s"]) and finite(r["runtime_s"]) and
          0 < total < total+r["supplied_s"] <= r["runtime_s"] <= 180, "Runtime or coverage")
    return seed


def overview(data):
    out = ["# Can the reader choose an instruction from worked examples?", "",
           "[Protocol](../CONTEXT-CHOICE.md) · [All counts, margins and costs](DETAIL.md) · "
           "[Native context study](../CONTEXT-CUES.md)", "",
           "This **external procedure** compares two possible rules using scores from "
           "the original frozen single-question reader. For each demonstration it asks "
           "which instruction makes the displayed answer more likely. It adds up that "
           "evidence and asks the reader to answer the last question using the selected "
           "instruction. No training took place during this test.", "",
           "![Strict success over example count](choice.svg)", "",
           "## Does seven beat one?", "",
           "Count identical target questions solved with a generated stop under **all "
           "three histories**, out of 48 per seed. U and V share example answers, U "
           "and W share example keys. V and W need the same final answer. The other "
           "panel uses different demonstration tables. Gained and lost compare seven "
           "with one on the same questions. Supplied gives the reader the correct rule.", "",
           "|Seed|Table|One|Seven|Kept|Gained|Lost|Change|Supplied|",
           "|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for seed in PINS:
        if seed not in data:
            out.append(f"|{seed}|Pending| | | | | | | |")
            continue
        for name in PANELS:
            panel = data[seed]["panels"][name]
            end = panel["7"]
            t = end["one"]
            out.append(f'|[{seed}]({seed}.json)|{name}|{panel["1"]["answer"]["uvw"]}|'
                       f'{end["answer"]["uvw"]}|{t["kept"]}|{t["gained"]}|{t["lost"]}|'
                       f'{t["gained"]-t["lost"]:+d}|{data[seed]["supplied"]["uvw"]}|')
    out += ["", "## What breaks when we change the examples?", "",
            "Rule counts correct operation choices on all three histories at seven. "
            "Both requires both the rule and stopped answer on all three. Reverse "
            "changes only the order. Rotate shifts each displayed answer one key. "
            "Missing removes the answer symbols. These last three count stopped "
            "answer triples. With zero evidence the procedure defaults to A.", "",
            "|Seed|Table|Rule|Answer|Both|Reverse|Rotate|Missing|",
            "|---:|---|---:|---:|---:|---:|---:|---:|"]
    for seed, r in sorted(data.items()):
        for name in PANELS:
            p = r["panels"][name]
            end = p["7"]
            out.append(f'|{seed}|{name}|{end["rule"]["uvw"]}|{end["answer"]["uvw"]}|'
                       f'{end["both"]}|{p["reverse"]["answer"]["uvw"]}|'
                       f'{p["rotate"]["answer"]["uvw"]}|{p["missing"]["answer"]["uvw"]}|')
    out += ["", "No hidden-rule claim is possible at zero examples. These are repeated "
            "development observations on the same questions. The other panel uses "
            "24 reciprocal pairs. No blind performance or cross-device speed claim.", ""]
    return "\n".join(out)


def detail(data):
    out = ["# Evidence for each length", "", "[Overview](README.md)", "",
           "A score query is a forward for one candidate on one displayed example. "
           "A final generation uses two forwards. Costs include choosing a rule and "
           "answering all 144 histories for that row, synchronized on the GPU. Each "
           "run also includes a separate 144-generation supplied-rule check. Total "
           "runtime includes loading and verifying the checkpoint. Desktop load varied.", "",
           "|Seed|Scores|Generations|Forward sequences|Supplied s|Total s|Peak allocated MiB|",
           "|---:|---:|---:|---:|---:|---:|---:|"]
    for seed, r in sorted(data.items()):
        a, b = r["score_queries"], r["final_queries"]
        out.append(f'|{seed}|{a}|{b}|{a+2*b}|{r["supplied_s"]:.3f}|'
                   f'{r["runtime_s"]:.3f}|{r["peak_B"]/2**20:.1f}|')
    out += ["", "Rule and answer columns show both-correct pairs and all-correct "
            "triples out of 48. Δ+ and Δ− count gains and losses of complete answer "
            "triples from the preceding prefix, or from ordinary seven for controls. "
            "Margins are mean true minus alternative summed log probabilities, in "
            "nats per history of each type. A larger margin may reflect more terms. "
            "Ties count all 144 histories, including defaults when evidence is absent.", ""]
    for seed, r in sorted(data.items()):
        for name in PANELS:
            p = r["panels"][name]
            out += [f"## {seed} · {name}", "",
                    "|Examples|Rule UV|UW|VW|UVW|Answer UV|UW|VW|UVW|Δ+|Δ−|U nats|V nats|W nats|Ties|Scores|Seconds|",
                    "|---|"+"---:|"*16]
            for mode in MODES:
                row = p[mode]
                vs = row.get("previous")
                vals = [row[k][v] for k in ("rule", "answer") for v in (*PAIR, "uvw")]
                vals.extend([vs["gained"], vs["lost"]] if vs else ["—", "—"])
                vals.extend(f'{row["margin"][v]:.3f}' for v in VIEWS)
                vals.extend([row["ties"], row["score_queries"], f'{row["seconds"]:.3f}'])
                out.append(f"|{mode}|"+ "|".join(map(str, vals))+"|")
            out.append("")
    return "\n".join(out)


def chart(data):
    """Use a fixed scale for each pair of rows so a one-table change stays visible."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="676" '
           'viewBox="0 0 1080 676" role="img" aria-labelledby="heading intro">',
           '<title id="heading">Choosing a rule from worked examples</title>',
           '<desc id="intro">Numbers of complete triples out of 48. '
           'Each set of four rows uses one frozen reader. See the table for paired changes.</desc>',
           '<rect width="1080" height="676" fill="#f3f6fa"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=15, weight=400, color="#193245", anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{value}</text>')

    text(28, 42, "Can more examples identify the missing rule?", 28, 700)
    text(28, 72, "Two candidates scored separately   /   Frozen 30.45M readers   /   Correct triples out of 48",
         17, color="#425e76")
    text(28, 112, "Seed", weight=700)
    text(115, 112, "Evidence", weight=700)
    text(216, 112, "Measure", weight=700)
    for i in range(8):
        text(356+92*i, 112, f"{i} shown", 14, 700, anchor="middle")
    for index, seed in enumerate(PINS):
        start = 125+index*157
        out.append(f'<rect x="20" y="{start}" width="1040" height="146" rx="9" fill="white"/>')
        text(29, start+79, seed, 17, 700)
        if seed not in data:
            text(355, start+79, "Pending")
            continue
        for k, source in enumerate(PANELS):
            y = start+7+69*k
            text(115, y+37, source.capitalize(), 15, 600)
            panel = data[seed]["panels"][source]
            for j, metric in enumerate(("rule", "answer")):
                color = ("#345180", "#025e59")[j]
                base = y+32*j
                text(216, base+21, metric.capitalize(), 14, 600, color)
                for i in range(8):
                    v = panel[str(i)][metric]["uvw"]
                    x = 356+92*i
                    out.append(f'<rect x="{x-42}" y="{base}" width="84" height="29" '
                               f'fill="{color}" fill-opacity="{.07+.93*v/N:.4f}" rx="4">'
                               f'<title>{seed} {source}, {i} examples, {metric} {v}/48</title></rect>')
                    if v >= 30:
                        ink = "#ffffff"
                    elif v >= 17:
                        ink = "#07151d"
                    else:
                        ink = color
                    text(x, base+20, v, 15, 700, ink, "middle")
    text(28, 621, "Rule requires three correct choices. Answer requires three correct values and stops.", 16, 600)
    text(28, 650, "Same uses the target table. Other uses a different table. Zero shown leaves the instruction ambiguous.",
         15, color="#425e76")
    return "\n".join([*out, "</g></svg>", ""])


def render(folder, verify=True):
    data = {}
    for path in sorted(folder.glob("*.json")):
        row = json.loads(path.read_text())
        seed = check_run(row)
        check(path.name == f"{seed}.json" and seed not in data, "Wrong seed or duplicate")
        data[seed] = row
    check(data, "Missing frozen evidence")
    files = {"README.md": overview(data), "DETAIL.md": detail(data), "choice.svg": chart(data)}
    for name, body in files.items():
        if verify:
            check((folder/name).read_text() == body, f"Changed {name}")
        else:
            with (folder/name).open("x") as f:
                f.write(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    render(args.folder, args.check)
