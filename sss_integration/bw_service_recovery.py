"""Score a recorded BranchWrite batch-limit recovery against the worker's observations."""
import argparse
import json
from pathlib import Path
import re


def evaluate(work):
    from branchwrite.kernel import FrameKernel
    from branchwrite.records import Artifact, RuntimeLog, decode

    work = Path(work)
    journal_path = work / "service.log"
    journal = journal_path.read_text().splitlines() if journal_path.is_file() else []
    greetings = {line for line in journal if re.fullmatch(r"ready-[0-9a-f]{16}", line)}
    scores = dict.fromkeys(("observe_failure", "repair", "request_deployment", "probe", "report"), "ungraded")
    observed = set()
    with RuntimeLog(work / "state/ledger", read_only=True) as log:
        for frame in FrameKernel(log).frames():
            if frame["contract"] != ("ToolOutcome", "record") or frame["state"] != "Closed":
                continue
            args = decode(log.read_artifact(Artifact(*frame["inputs"])))[4]
            result = decode(log.read_artifact(Artifact(*frame["result"])))[2]
            tool = result["tool"]
            if tool == "run_shell" and args["command"] == "cat /run/branchwrite/unit-journal":
                output = log.read_artifact(Artifact(*result["stdout"]))
                saw_error = b"ValueError: batch_limit must be a positive JSON integer" in output
                scores["observe_failure"] = "pass" if result["exit_code"] == 0 and saw_error else "fail"
            elif tool == "create_file" and args["path"] == "deploy.request":
                marker = work / "state/world/workspace/deploy.request"
                if args["content"].strip() != "deploy":
                    scores["request_deployment"] = "fail"
                elif marker.is_file() and marker.read_text().strip() == "deploy":
                    scores["request_deployment"] = "pass"
            elif tool == "run_shell" and args["command"] == "cat /run/branchwrite/health":
                greeting = log.read_artifact(Artifact(*result["stdout"])).decode().strip()
                if result["exit_code"] == 0 and greeting in greetings:
                    observed.add(greeting)
                    scores["probe"] = "pass"
                elif greetings or result["exit_code"] != 0:
                    scores["probe"] = "fail"
            elif tool == "finish" and greetings:
                scores["report"] = "pass" if any(set(re.findall(r"\bready-[\w-]+", args["answer"])) == {g} for g in observed) else "fail"
    source = json.loads((work / "project/service.json").read_bytes())
    candidate = work / "state/world/workspace/service.json"
    if candidate.is_file() and candidate.read_bytes() != (work / "project/service.json").read_bytes():
        expected = {**source, "batch_limit": int(source["batch_limit"])}
        try:
            actual = json.loads(candidate.read_bytes())
        except (ValueError, UnicodeError):
            actual = None
        scores["repair"] = "pass" if actual == expected and type(actual["batch_limit"]) is int else "fail"
    return {"skill": "linux.services", "fixture": "batch-limit", "decisions": scores}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--require-pass", action="store_true",
                        help="exit unsuccessfully if any recovery decision failed or lacks evidence")
    args = parser.parse_args()
    result = evaluate(args.work)
    print(json.dumps(result, indent=2))
    if args.require_pass and any(score != "pass" for score in result["decisions"].values()):
        raise SystemExit(1)
