"""Join sealed horizon histories to the separately executed 96-family assessment."""

import argparse
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_schedule import STEPS, indices
from .audit_structured_replication import check_eval, reduce_eval, require
from .structured_horizon import PUBLIC, sustained, verify as verify_copy

ROTATION = (("packet_on", "repeat"), ("sequence_on", "new"), ("packet_on", "new"),
            ("sequence_on", "repeat"), ("packet_off", "repeat"), ("sequence_off", "new"),
            ("packet_off", "new"), ("sequence_off", "repeat"))
PANEL = "985c9037d7c84064d54247e16e05ad36ceef34d9563157b69cab4b242981e1c3"
VALIDATION = "11d04d227f314a05237bd09409edcae9a3b7e5831ad212e69f8cbde9c2882821"


def schedule(number):
    if number not in range(1, 9):
        raise ValueError("Unknown block")
    return tuple((7311+j, *ROTATION[(j+number-1) % 8]) for j in range(3))


WAVE = schedule(1)


def reduce(train, confirmation, seed, cell, mode):
    source = Path(str(seed))/(cell+"-"+mode+"-main")
    run = json.loads((train/source/"run.json").read_bytes())
    record = json.loads((confirmation/source.with_suffix(".json")).read_bytes())
    require(record["design"] == run["design"] and record["endpoint"] == file_sha256(train/source/"endpoint.pt")
            and record["endpoint"] == run["overhead"][-1]["checkpoint"], "Changed endpoint")
    reads = []
    for i, row in enumerate(run["rows"]):
        compact = reduce_eval(row, run["rows"][i-1] if i else None)
        loc = row["locator"]
        require(loc["model"] == row["model"] and loc["step"] == row["step"], "Unmatched locator")
        compact.update(peak=row["peak"], location=[{
            name: dict(original=z["rows"], strict=z["all_rows"], extracted=z["direct"]["groups"])
            for name, z in stage["locations"].items()} for stage in loc["stages"]])
        if row["step"] >= 768:
            compact["interventions"] = {name: dict(exact=z["scores"]["exact"], groups=z["scores"]["groups"])
                                         for name, z in loc["patches"].items()}
        reads.append(compact)
    gain = sustained(*(run["rows"][i]["groups"] for i in (3, -2, -1)))
    return dict(design=run["design"], restart=run["restart"], endpoint=record["endpoint"],
                overhead=run["overhead"], panel_selection=record["selection"], prior=record["prior"],
                rows=reads, sustained=gain, fresh=reduce_eval(record["heldout"]), assessment_s=record["elapsed"])


def validate(run, key, control):
    d, rows, fresh = run["design"], run["rows"], run["fresh"]
    seed, cell, mode = key
    require((d["seed"], d["cell"], d["mode"], d["fork"]) == (*key, "main")
            and d["order"] == digest(indices(seed, mode == "new"))
            and d["validation"] == VALIDATION and d["device"] == "cuda"
            and d["initial"] == rows[0]["model"] and control["valid"]
            and all(d[k] == control["design"][k] for k in ("practice", "parameters", "initial", "seed"))
            and run["restart"]["step"] == 2 and run["restart"]["split"] == 1, "Wrong design")
    require(tuple(x["step"] for x in rows) == STEPS, "Missing steps")
    saves = [r for r in run["overhead"] if "checkpoint" in r]
    require(tuple(x["step"] for x in saves) == STEPS[3:] and all(x["save_s"] > 0 for x in saves)
            and saves[-1]["checkpoint"] == run["endpoint"], "Incomplete receipts")
    for i, row in enumerate(rows):
        check_eval(row, 48, 24)
        require(row["peak"] > 0 and row["probe_s"] > 0 and row["train_s"] >= 0 and 0 <= row["first"] <= 48
                and (0 <= row["recent"] <= 48 if i else row["recent"] is None), "Missing interval")
        for stage, loc in zip(row["stages"], row["location"], strict=True):
            require(loc["attention"]["original"] == stage["top_row"] and loc["oracle"]["extracted"] == 48
                    and loc["oracle"]["strict"] == 48 and loc["wrong"]["original"] == 0, "Invalid row control")
        if row["step"] >= 768:
            require(row["interventions"]["oracle"]["exact"] == row["patches"]["support"]["exact"]
                    and row["interventions"]["wrong"]["exact"] == row["patches"]["wrong"]["exact"],
                    "Invalid patch")
        if i:
            for name, field in (("groups","groups"), ("correct","exact")):
                t = row["change"][name]
                require(t["retained"]+t["lost"] == rows[i-1]["stages"][-1][field]
                        and t["retained"]+t["gained"] == row["stages"][-1][field], "Inconsistent change")
    check_eval(fresh, 96, 24)
    require(fresh["model"] == rows[-1]["model"] and fresh["panel"] == PANEL and fresh["step"] == STEPS[-1]
            and run["panel_selection"] == "5c3f5bbebfbab569e9ff9411b5f8db00a9e4b08a381029e0c476e7beef44d03e"
            and run["prior"] == "58b9ce6c2851437ebd2ab931907f0e06091753bf03e98d06820cef78eff967a3",
            "Unmatched fresh assessment")
    gain = run["sustained"]
    require(sum(v for k, v in gain.items() if k != "net") == 48 and gain["net"] == gain["new"]-gain["lost"]
            and gain["persistent"]+gain["new"] == rows[-1]["change"]["groups"]["retained"]
            and gain["persistent"]+gain["recovered"]+gain["last_loss"]+gain["lost"]
            == rows[3]["stages"][-1]["groups"], "Wrong retention")


def audit(runs, number=1):
    controls = {(r["design"]["seed"], r["design"]["cell"]): r
                for r in verify_copy(json.loads(PUBLIC.read_bytes()))}
    for key, run in zip(schedule(number), runs, strict=True):
        validate(run, key, controls[key[0], key[1].split("_")[0]+"_copy"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--block", type=int, default=1, choices=range(1, 9))
    p.add_argument("--sources", type=Path, nargs=2)
    args = p.parse_args()
    if args.sources:
        runs = [reduce(*args.sources, *key) for key in schedule(args.block)]
        audit(runs, args.block)
        with args.path.open("x") as f:
            for r in runs:
                print(json.dumps(r, allow_nan=False, separators=(",", ":")), file=f)
    runs = list(map(json.loads, args.path.read_bytes().splitlines()))
    audit(runs, args.block)
    print(file_sha256(args.path))
    for r in runs:
        print(r["design"]["seed"], r["sustained"], r["fresh"]["stages"][-1]["groups"])


if __name__ == "__main__":
    main()
