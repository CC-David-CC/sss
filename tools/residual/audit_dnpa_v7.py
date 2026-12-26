"""Check public feedback timing and cumulative coverage on regenerated panels."""

from pathlib import Path
from sss.suites.ascii_school.dnpa_binding import BUDGETS, SEEDS, STEPS
from sss.suites.ascii_school.dnpa_forecast import ARMS
from .audit_dnpa_v6 import audit as audit_binding

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v7"


def audit(root=ROOT):
    rows, results = audit_binding(root, forecast=True)
    for b in BUDGETS:
        for a in ARMS:
            for s, r in zip(SEEDS, results[b][a], strict=True):
                whole = r["feedback"]
                parts = [rows[s,b,a,t]["feedback"] for t in STEPS[1:]]
                for k in ("steps", "wait", "zero", "forecast", "winner_correct", "ties", "resolved_correct"):
                    if sum(x[k] for x in parts) != whole[k]:
                        raise ValueError("Inconsistent feedback counts")
                if whole["steps"] != 48 or (r["lead_s"] is None) != (whole["wait"] == 48):
                    raise ValueError("Invalid chronology")
                for x in parts:
                    n = x["steps"]
                    if (x["wait"] + x["zero"] + x["forecast"] != n
                            or not 0 <= x["ties"] <= 16*n - x["resolved_correct"]
                            or not 0 <= x["winner_correct"] <= 16*n or not 0 <= x["brier"] <= 1):
                        raise ValueError("Invalid forecast totals")
                for k in ("brier", "actual", "correction"):
                    if abs(sum(x["steps"]*x[k] for x in parts)/48 - whole[k]) > 1e-8:
                        raise ValueError("Incorrect forecast mean")
                if a in ("lag8", "abstain", "wait") and parts[0]["ties"] != 128:
                    raise ValueError("Premature forecast")
                if a == "wait" and rows[s,b,a,8]["training"] != rows[s,b,"exact",8]["training"]:
                    raise ValueError("Wait differs from exact before any forecast is available")
                if a == "abstain" and rows[s,b,a,8]["training"] != rows[s,b,"ready",8]["training"]:
                    raise ValueError("Abstention changed the ready-only prefix")
    return rows, results


if __name__ == "__main__":
    rows, results = audit()
    for b in BUDGETS:
        for a in ARMS:
            print(b, a, [r["groups"] for r in results[b][a]])
