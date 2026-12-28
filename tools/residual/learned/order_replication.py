"""Compare the registered E3 schedules in three complete, paired reader histories."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from sss.records import file_sha256
from sss.suites.ascii_school.learned.curriculum import COMMON, SEEDS
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import publish, stable

from .order_matrix import ARMS, DOCS, N, PANELS, STEPS, checked, paired_rows

INSTRUCTIONS = ("BA", "AD", "CB", "BD", "DB")
LABELS = ("Concentrated", "Balanced")
INK, MUTED = "#102e40", "#425f72"
TONES = ("#934212", "#02675d")
STATUSES = ("retained", "lost", "gained", "neither")


def replicated(inputs, settings, parents):
    """One request alignment per panel. Keep panel, training seed and table as distinct units."""
    need(set(INSTRUCTIONS) == set(COMMON), "Different held-out design")
    panels = {p: {} for p in PANELS}
    matched = {p: {} for p in PANELS}
    identities = set()
    for scores, actions, expected_census in inputs:
        key, grids = checked(scores, actions, settings, parents)
        seed = int(key)
        for panel in PANELS:
            need(seed not in panels[panel], "Duplicate seed")
            comparison = scores["paired"][key][panel]
            paired_rows(grids[panel], comparison)
            pairs = comparison["matched"]
            # The five instruction sets partition the common panel even when two
            # instructions call the same relation or answer the same symbol.
            for field in STATUSES:
                need(sum(pairs[k][field] for k in COMMON) == pairs["common"][field],
                     "Turnover does not partition")
            for i, total in enumerate(pairs["common"]["per_table"]):
                need(all(sum(pairs[k]["per_table"][i][j] for k in COMMON) == total[j]
                         for j in (0, 1)), "Table partitions disagree")
            panels[panel][seed] = grids[panel]
            matched[panel][seed] = pairs
        run = scores["runs"][key+"-balanced"]
        # The bank identity includes this reader's answers. Two different
        # readers can differ on the exact same table and request inventory.
        need(run["bank"] == expected_census, "Different reader census")
        identities.add(tuple(run["fingerprints"][STEPS[0]][p]["ids"] for p in PANELS))
    need(all(set(panels[p]) == set(SEEDS) for p in PANELS), "All three paired histories required")
    need(len(identities) == 1, "Changed development requests")
    return panels, matched


def direction(deltas):
    """Do not declare a winner on mixed signs or hide a tie."""
    if all(v == 0 for v in deltas):
        return "Tied in every history"
    if min(deltas) < 0 < max(deltas):
        return "Mixed directions, unresolved"
    if 0 in deltas:
        return "Includes a tie"
    return "Balanced higher in all three" if min(deltas) > 0 else "Concentrated higher in all three"


def part(row):
    return f'{row["original"]} / {row["fixed"]} / {row["strict"]}'


def table(panels, matched):
    out = ["# Which unfamiliar instructions did the controllers retain?", "",
           "All 30,451,712 reader parameters stayed frozen. Each 24,648-parameter controller "
           "received action targets and responses from its own reader’s single-call census. "
           "These are offline development results. Online verification and confirmation are separate.", "",
           "![Retained paths by program, controller and seed](orders.svg)", "",
           "Each seed contributes one paired comparison. A group counts only if it passed at both "
           "9,216 and 12,288 updates. The table cells below show **original / fixed instruction / "
           "all six views**, out of 144. Fixed instruction also checks a changed key and reordered rows. "
           "The remaining views change the program and can cross practice boundaries.", "",
           "Balanced practice includes AB, DA and BC, the reverses of BA, AD and CB. "
           "Neither arm practiced BD or DB. Those two orders involve the same unordered pair. "
           "Several pairings change together, which limits conclusions about any one pairing.", ""]
    for panel in ("fresh", "validation"):
        out.extend([f"## {panel.capitalize()}", "",
                    "| Seed | Practice | " + " | ".join(INSTRUCTIONS) + " |",
                    "|---:|---|" + "---:|"*len(INSTRUCTIONS)])
        for seed in SEEDS:
            for arm, label in zip(ARMS, LABELS, strict=True):
                grid = panels[panel][seed][arm]
                out.append(f"| [{seed}](../E3-{seed}/MATRIX.md) | {label} | "
                           + " | ".join(part(grid[k]) for k in INSTRUCTIONS) + " |")
        out.extend(["", "### Difference in strict paths", "",
                    "Subtract concentrated from balanced for the same requests within each seed. "
                    "A positive count favors balanced practice. The final row counts all 720 groups. "
                    "The mean gives each training history equal weight. See each linked matrix "
                    "for paired uncertainty across table sets within that history.", "",
                    "| Program | 7612 | 7613 | 7614 | Mean in percentage points | Across seeds |",
                    "|---|---:|---:|---:|---:|---|"])
        for k in (*INSTRUCTIONS, "common"):
            diffs = [matched[panel][s][k]["gained"]-matched[panel][s][k]["lost"] for s in SEEDS]
            n = N*(len(COMMON) if k == "common" else 1)
            out.append(f'| {k if k != "common" else "All five"} | '
                       + " | ".join(f"{x:+d}" if x else "0" for x in diffs)
                       + f" | {100*sum(diffs)/(len(SEEDS)*n):+.2f} | {direction(diffs)} |")
        out.extend(["", "### Turnover between schedules", "",
                    "These counts compare already retained groups. Gained means only balanced "
                    "retained the group. Lost means only concentrated retained it.", "",
                    "| Seed | Program | Both | Gained | Lost | Neither | Total |",
                    "|---:|---|---:|---:|---:|---:|---:|"])
        for seed in SEEDS:
            for k in ("BA", "common"):
                row = matched[panel][seed][k]
                out.append(f'| {seed} | {k if k == "BA" else "All five"} | {row["retained"]} | '
                           f'{row["gained"]} | {row["lost"]} | {row["neither"]} | {row["n"]} |')
        out.append("")
    return "\n".join(out)


def chart(panels):
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", viewBox="0 0 1192 968",
                     width="1192", height="968", role="img", **{"aria-labelledby": "title desc"})
    ET.SubElement(svg, "title", id="title").text = "Which two-letter instructions survived both readings?"
    ET.SubElement(svg, "desc", id="desc").text = (
        "Strict successes on each of five withheld orders, out of 144. "
        "A tick marks the count when keeping the instruction fixed. The accompanying table gives all values.")

    def box(x, y, w, h, color):
        ET.SubElement(svg, "rect", x=str(x), y=str(y), width=str(w), height=str(h), fill=color)

    def text(x, y, value, size=17, weight=400, color=INK):
        ET.SubElement(svg, "text", x=str(x), y=str(y), fill=color,
                      **{"font-family": "DejaVu Sans, sans-serif", "font-size": str(size),
                         "font-weight": str(weight)}).text = str(value)

    box(0, 0, 1192, 968, "#ffffff")
    text(34, 39, "S³   /   LEARNED COMPOSITION    •    30M FROZEN READER", 16, 700, TONES[1])
    text(33, 84, "Which instructions survived both readings?", 34, 700)
    text(34, 119, "Each bar counts groups that passed all six views at both 9,216 and 12,288 updates. Maximum 144.", 18)
    text(34, 148, "The dark tick shows how many passed when the two letters stayed fixed.", 17, 400, MUTED)
    for panel, y in (("fresh", 200), ("validation", 564)):
        text(34, y, panel.capitalize(), 22, 700)
        for j, name in enumerate(INSTRUCTIONS):
            text(285+174*j, y, name, 21, 700)
        for i, seed in enumerate(SEEDS):
            top = y+16+104*i
            box(28, top, 1136, 97, "#f2f6f8" if i % 2 == 0 else "#f9fafb")
            text(40, top+55, seed, 18, 700)
            for t, (arm, label) in enumerate(zip(ARMS, LABELS, strict=True)):
                yy = top+31+41*t
                text(104, yy, label, 16, 700, TONES[t])
                for j, name in enumerate(INSTRUCTIONS):
                    d = panels[panel][seed][arm][name]
                    x = 285+174*j
                    value = d["strict"]
                    box(x, yy-14, 112, 15, "#d5e1e6")
                    box(x, yy-14, f"{112*value/N:.3f}", 15, TONES[t])
                    box(f"{x-1+112*d['fixed']/N:.3f}", yy-18, 2, 23, INK)
                    text(x+121, yy, value, 16, 700)
    text(34, 927, "BA, AD and CB have a practiced reverse in the balanced schedule. BD and DB were unseen both ways.", 17)
    text(34, 953, "Recorded reader calls   •   Development panels   •   12 table pairs × 12 starting keys per program", 16, 400, MUTED)
    return ET.tostring(svg, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--pair", action="append", nargs=4, required=True,
                        metavar=("FOLDER", "SCORES_SHA256", "ACTIONS_SHA256", "CENSUS_SHA256"))
    args = parser.parse_args()
    loaded = []
    for folder, scores_pin, actions_pin, census_pin in args.pair:
        path = Path(folder)
        need(path.is_dir() and not path.is_symlink(), "Expected a sealed pair directory")
        loaded.append((json.loads(stable(path/"scores.json", scores_pin)),
                       json.loads(stable(path/"actions.json", actions_pin)), census_pin))
    settings, parents = [json.loads((DOCS/name).read_bytes()) for name in ("controller.json", "parents.json")]
    panels, matched = replicated(loaded, settings, parents)
    outputs = {"orders.svg": chart(panels), "REPLICATION.md": table(panels, matched).encode()}
    args.out.mkdir(mode=0o700)
    for name, raw in outputs.items():
        publish(args.out/name, raw)
        print(file_sha256(args.out/name), name)


if __name__ == "__main__":
    main()
