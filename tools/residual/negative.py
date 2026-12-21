"""Fault injection against private copies. Never edit the snapshot inputs."""

import os
import shutil
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from sss.suites.ascii_school.residual_report import collect, contrasts
from sss_integration.ascii_explorer import build, embedded

src = Path(sys.argv[1])
before = collect(src)
assert len(before["runs"]) == len(before["pairs"]) == 18
assert all(p["eligible"] for p in before["pairs"])
assert "<" not in embedded({"label": "</script>=1+1"})
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp) / "copy"
    shutil.copytree(src, base)
    # Only the disposable copy is writable, even when the input tree is sealed.
    base.chmod(0o700)
    for child in base.rglob("*"):
        child.chmod(0o700 if child.is_dir() else 0o600)
    (base / "4201-D/complete.json").unlink()
    (base / "4202-F/r000004/assessment.json").write_text('{"bogus":1}')
    (base / "4203-H/complete.json").unlink()
    (base / "4203-H/r000004").rename(base / "4203-H/.uncommitted")
    shutil.copytree(base / "4203-P2", base / "duplicate")
    result = collect(base)
    assert len(result["excluded"]) == 1 and len(result["runs"]) == 17
    assert not any(p["eligible"] for p in result["pairs"] if p["seed"] == 4201)
    row = next(
        row
        for row in result["runs"]
        if row["config"]["seed"] == 4203 and row["config"]["arm"] == "H"
    )
    assert row["status"] == "partial" and len(row["rounds"]) == 3
    runs = {(x["config"]["seed"], x["config"]["arm"]): x for x in result["runs"]}
    runs[4202, "P4"]["match"] = "bad"
    assert any("mismatch" in x["reason"] for x in contrasts(runs))
    dst = Path(tmp) / "preview"
    build(base, dst)
    with sync_playwright() as p:
        chrome = p.chromium.launch(
            executable_path=os.environ.get("SSS_BROWSER"), args=["--disable-gpu"]
        )
        page = chrome.new_page(offline=True)
        page.set_default_timeout(5000)
        page.goto((dst / "index.html").as_uri())
        assert "Quarantined 1" in page.inner_text("#screen")
        page.select_option("#arm", "F")
        assert "Incomplete" in page.inner_text(".metrics")
        page.select_option("#status", "Partial")
        assert "Await final commit" in page.inner_text("#screen")
        assert page.evaluate(
            "displayed.every(x=>!x.eligible && x.fresh_delta_pp===null)"
        )
        page.select_option("#status", "Complete")
        page.select_option("#seed", "4201")
        assert "Missing same-seed" in page.inner_text("#screen")
        chrome.close()
    (base / "duplicate/complete.json").unlink()
    result = collect(base)
    assert len(result["excluded"]) == 2 and len(result["runs"]) == 16
    assert not any(x["seed"] == 4203 and x["arm"] == "P2" for x in result["pairs"])
assert collect(src) == before
print(
    "PASS incomplete rounds, mixed seeds, data corruption, unmatched budgets, duplicates, unmodified source"
)
