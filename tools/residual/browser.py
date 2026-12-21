"""Exercise a built preview without a server."""

import csv
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
proof = Path(sys.argv[2]).resolve()
proof.mkdir(mode=0o700, parents=True, exist_ok=False)
with sync_playwright() as p:
    executable = os.environ.get("SSS_BROWSER")
    browser = p.chromium.launch(
        executable_path=executable,
        headless=True,
        args=["--disable-gpu", "--disable-dev-shm-usage"],
    )
    ctx = browser.new_context(offline=True, viewport={"width": 1380, "height": 980})
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "request",
        lambda r: (
            errors.append(r.url)
            if not r.url.startswith(("file:", "blob:", "data:"))
            else None
        ),
    )
    page.set_default_timeout(4500)
    page.goto((root / "index.html").as_uri())
    assert not errors, errors

    def export(mode):
        with page.expect_download() as info:
            page.click("#" + mode)
        f = info.value.path()
        if mode == "csv":
            return list(csv.DictReader(f.open()))
        return json.loads(f.read_bytes())

    def measure():
        return page.evaluate("displayed")

    page.screenshot(path=proof / "summary.png")
    assert len(measure()) == 18
    page.select_option("#seed", "4202")
    page.select_option("#horizon", "2")
    page.reload()
    assert page.input_value("#seed") == "4202"
    assert len(measure()) == 6
    assert export("manifest")["rows"] == measure()
    rows = export("csv")
    assert len(rows) == 6
    for row, want in zip(rows, measure(), strict=True):
        for k, v in want.items():
            assert row[k] == (
                "" if v is None else str(v).lower() if isinstance(v, bool) else str(v)
            ) or (isinstance(v, float) and float(row[k]) == v), (k, row[k], v)
        file = root / "records" / (row["config"] + "-2.json")
        raw = json.loads(file.read_bytes())
        assert (
            raw["configuration"]["seed"] == 4202
            and int(row["frozen"]) == raw["measurement"]["frozen"]
        )
    page.locator("circle").last.focus()
    page.keyboard.press("Enter")
    assert "Configuration" in page.inner_text("#evidence")
    page.click("#reset")
    page.keyboard.press("ArrowRight")
    assert page.locator("#slot").count() == 1
    page.select_option("#slot", "7")
    page.select_option("#point", "3")
    assert len(export("csv")) == 32
    page.screenshot(path=proof / "trace.png")
    page.keyboard.press("Tab")
    page.click("[data-view=plan]")
    assert len(export("csv")) == 18
    assert all(r["status"] == "pending" for r in measure())
    page.click("[data-view=triage]")
    assert len(export("csv")) == 115
    page.select_option("#wave", "CPU")
    assert len(measure()) == 20
    page.select_option("#gate", "80")
    page.reload()
    assert page.input_value("#gate") == "80"
    page.click("[data-goto='61']")
    assert measure()[0]["id"] == 61
    page.click("#reset")
    page.click("[data-view=triage]")
    page.select_option("#panel", "Q4 training")
    assert len(measure()) == len(export("csv")) == 4
    assert next(x for x in measure() if x["mode"] == "q4-direct")["stable16"] == 108
    assert measure()[0]["train_peak"] is None
    page.select_option("#sample", "4202")
    page.reload()
    assert all(x["seed"] == 4202 for x in measure())
    page.locator('circle[data-measure="scratch/q4-stream/4202/256"]').first.press(
        "Enter"
    )
    assert page.locator("#evidence tbody tr").count() == 21
    assert "needle" in page.inner_text("#evidence")
    page.select_option("#sample", "4201")
    page.screenshot(path=proof / "scratch.png", full_page=True)
    page.select_option("#panel", "Q1 Q2 Q4")
    assert len(measure()) == len(export("csv")) == 4
    assert [r["exact"] for r in measure()] == [434, 336, 4, 321]
    page.select_option("#sample", "4203")
    page.reload()
    assert [r["stable16"] for r in measure()] == [206, 150, 0, 119]
    page.locator('circle[data-measure="scratch/q1-sum4/4203/256"]').first.press("Enter")
    assert page.locator("#evidence tbody tr").count() == 21
    assert (
        page.locator("#evidence a").first.get_attribute("href")
        == "low256/q1-sum4/rounds.csv"
    )
    page.select_option("#sample", "4201")
    page.screenshot(path=proof / "low256.png", full_page=True)
    page.select_option("#panel", "Q3 sums")
    assert len(measure()) == len(export("csv")) == 5
    assert [r["exact"] for r in measure()] == [434, 91, 72, 61, 65]
    page.select_option("#sample", "4203")
    page.reload()
    assert [r["exact"] for r in measure()] == [411, 64, 90, 90, 76]
    page.locator('circle[data-measure="scratch/q3-fp32/4203/256"]').first.press("Enter")
    assert page.locator("#evidence tbody tr").count() == 21
    assert page.locator("#evidence a").first.get_attribute("href") == "q3-256/q3-fp32/rounds.csv"
    page.select_option("#sample", "4201")
    page.screenshot(path=proof / "q3-256.png", full_page=True)
    page.select_option("#panel", "Learned loops")
    data = measure()
    assert len(data) >= 36 and all(
        x["net_points"] == x["exact"] - x["wrong"] for x in data
    )
    assert all(x["constant_tables"] == 36 for x in data if x["round"] == 4)
    assert (
        next(x["net_points"] for x in data if x["arm"] == "full3" and x["round"] == 12)
        == -4
    )
    assert [int(x["net_points"]) for x in export("csv")] == [
        x["net_points"] for x in data
    ]
    page.locator('circle[data-measure="pointer/inner3/12"]').first.press("Enter")
    assert "candidate" in page.inner_text("#evidence")
    page.select_option("#loopPanel", "Fixed tables")
    page.reload()
    assert all(
        x["split"] == "fixed" and (x["round"] == 1 or x["lost"] is not None)
        for x in measure()
    )
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 1380, "height": 980})
    page.select_option("#loopPanel", "New tables")
    page.screenshot(path=proof / "learned-loops.png", full_page=True)
    page.select_option("#loopPanel", "Longer paths")
    if page.evaluate("'transfer' in data.pilots['learned-loops'].audits.at(-1)"):
        assert len(measure()) == len(export("csv")) == 15
        assert all(x["total"] == 72 for x in measure())
        assert all(x["continued"] == 0 for x in measure() if x["limit"] == 3)
    else:
        assert "Pending replay" in page.inner_text("body")
    page.select_option("#loopPanel", "New tables")
    page.select_option("#sample", "4202")
    assert all(x["seed"] == 4202 for x in measure())
    page.select_option("#panel", "Signed scores")
    page.select_option("#scoreRound", "12")
    assert page.is_disabled("#csv") and "Checkpoint unavailable" in page.inner_text(
        "body"
    )
    page.select_option("#sample", "4201")
    data = measure()
    assert len(data) == 13
    middle = next(r for r in data if r["policy"] == "adaptive" and r["arm"] == "inner3")
    assert (middle["correct"], middle["timely_wrong"], middle["net"]) == (138, 59, 60)
    assert all(x["learning_net"] is None for x in data)
    assert [
        middle[k + "_error"] for k in ("address", "terminal", "readout", "delimiter")
    ] == [29, 24, 6, 0]
    assert abs(middle["expected_hits"] - (111 + 1 / 6)) < 1e-7
    assert all(
        abs(x["signed_percent"] - 200 * x["accuracy"] + 100) < 1e-8 for x in data
    )
    for arm in ("full3", "inner3"):
        step = [x for x in data if x["arm"] == arm and x["policy"] != "adaptive"]
        for old, new in zip(step, step[1:]):
            assert (
                new["recovered"] - new["corrupted"] == new["correct"] - old["correct"]
            )
    page.locator('circle[data-measure="signed/full3/2"]').first.press("Enter")
    assert "calibration" in page.inner_text("#evidence")
    assert len(export("csv")) == 13 and export("manifest")["rows"] == data
    page.select_option("#scoreRound", "24")
    page.select_option("#sample", "4203")
    page.select_option("#scoreSplit", "Fixed")
    page.reload()
    assert page.input_value("#sample") == "4203"
    for x in measure():
        assert x["split"] == "fixed" and x["seed"] == "4203"
        if x["policy"] in ("1", "3", "adaptive"):
            assert x["learning_net"] == x["acquired"] - x["forgotten"]
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 1380, "height": 980})
    page.select_option("#sample", "4201")
    page.select_option("#scoreSplit", "New")
    page.screenshot(path=proof / "signed.png", full_page=True)
    page.select_option("#panel", "Frozen loops")
    assert len(measure()) == 10 and len(export("csv")) == 10
    assert {x["correct"] for x in measure() if x["blocks"] == 8} == {519}
    assert (
        next(x["order"] for x in measure() if x["condition"] == "inner2")
        == "1 2 3 4 5 6 3 4 5 6 7 8"
    )
    page.select_option("#panel", "Attention heads")
    assert len(measure()) == 8 and len(export("csv")) == 8
    assert all(
        x["arm"] == "D" and x["pass"] == 1 and x["key_share"] is not None
        for x in measure()
    )
    assert page.locator(".pairShade").count() == 64
    assert "D minus G" in page.inner_text("body")
    page.select_option("#headView", "Cross-entropy")
    page.select_option("#headArm", "F")
    assert measure()[0]["pass"] == 2 and export("manifest")["rows"] == measure()
    page.select_option("#headPass", "First")
    page.select_option("#sample", "4203")
    page.reload()
    assert all(
        x["pass"] == 1 and x["arm"] == "F" and x["seed"] == 4203 for x in measure()
    )
    assert all(abs(x["ce_" + str(x["head"])] - x["entropy"]) < 1e-5 for x in measure())
    page.screenshot(path=proof / "attention.png", full_page=True)
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=proof / "heads-mobile.png")
    page.set_viewport_size({"width": 1380, "height": 980})
    page.select_option("#headRound", "0")
    assert all(x["key_share"] is None for x in measure())
    assert "D minus G" not in page.inner_text("body")
    assert all(
        x["candidate"]
        == "ca7c18899ebf1e5195f5346b6417fbf66d9dbe6e6b1188fb63cfb34c8212937b"
        and x["candidate"] != x["parent"]
        for x in export("manifest")["rows"]
    )
    page.click("#reset")
    page.click("[data-view=triage]")
    page.select_option("#panel", "Directions")
    page.click("[data-cell='3']")
    assert len(export("csv")) == 25
    page.select_option("#sample", "4202")
    assert export("manifest")["rows"] == measure() and measure()[0]["seed"] == 4202
    page.screenshot(path=proof / "directions.png")
    page.select_option("#panel", "Depth")
    assert len(measure()) == 8 and measure()[-1]["forward"] == 512
    page.select_option("#panel", "Protection")
    assert sum(t["blocked"] for t in measure()) == 54504
    page.select_option("#panel", "Bit sensitivity")
    page.select_option("#sample", "4202")
    assert len(export("csv")) == 12 and all(r["seed"] == 4202 for r in measure())
    assert {r["bit"] for r in measure()} == set(range(4))
    page.screenshot(path=proof / "bits.png")
    page.select_option("#panel", "Rule evidence")
    assert [int(r["correct"]) for r in export("csv")] == [128, 384, 0]
    assert export("manifest")["rows"][2]["posterior_bits"] is None
    assert "Undefined" in page.inner_text("#screen")
    page.screenshot(path=proof / "rules.png")
    page.select_option("#panel", "Recurrent sensitivity")
    assert len(export("csv")) == 12 and export("manifest")["rows"] == measure()
    assert measure()[3]["rank"] == 8 and 0.38 < measure()[3]["recovered"] < 0.39
    page.locator("circle").first.focus()
    page.keyboard.press("Enter")
    assert "layers.0.o.weight" in page.inner_text("#evidence")
    page.select_option("#sample", "4203")
    assert all(r["seed"] == 4203 for r in measure())
    page.screenshot(path=proof / "sensitivity.png")
    page.select_option("#panel", "Dense learning")
    page.select_option("#sample", "4201")
    assert len(measure()) == 16 and measure()[-1]["last_frozen"] == 521
    assert sum(int(x["end"]) == 512 for x in export("csv")) == 1
    page.locator("circle").last.focus()
    page.keyboard.press("Enter")
    assert (
        "needle" in page.inner_text("#evidence")
        and page.locator("#evidence tbody tr").count() == 21
    )
    page.screenshot(path=proof / "dense.png")
    page.reload()
    page.select_option("#panel", "Weight formats")
    assert len(measure()) == 6 and measure()[4]["changed_rounds"] == 761
    page.select_option("#period", "Round 256")
    assert [int(r["models"]) for r in export("csv")] == [3] * 6
    assert measure()[3]["mean_lost"] == measure()[3]["mean_gained"] == 6
    page.reload()
    page.select_option("#panel", "Q4 correction")
    page.reload()
    correction = json.loads((root / "correction.json").read_bytes())
    assert measure() == correction["arms"] == export("manifest")["rows"]
    assert [int(r["fresh"]) for r in export("csv")] == [r["fresh"] for r in measure()]
    assert len(measure()) == page.locator("meter").count() == 6
    assert [
        float(x)
        for x in page.locator("meter").evaluate_all("els => els.map(e=>e.value)")
    ] == [r["lost_norm"] for r in measure()]
    assert "one answer" in page.inner_text("#screen")
    page.screenshot(path=proof / "correction.png")
    page.select_option("#panel", "Row swaps")
    swaps = json.loads((root / "displacement.json").read_bytes())
    for seed in ("4201", "4202", "4203"):
        page.select_option("#sample", seed)
        page.reload()
        rows = [r for r in swaps["counts"] if r["seed"] == int(seed)]
        assert len(rows) == 4 and measure() == rows == export("manifest")["rows"]
        assert [int(r["wrong"]) for r in export("csv")] == [r["wrong"] for r in rows]
        assert all(r["exact"] + r["wrong"] + r["outside"] == 576 for r in rows)
    page.select_option("#sample", "4201")
    page.screenshot(path=proof / "swaps.png")
    page.select_option("#panel", "Lookup keys")
    assert len(export("csv")) == 10 and measure()[0]["constant"] == 36
    assert "No round-32 checkpoint" in page.inner_text("#screen")
    page.screenshot(path=proof / "lookup.png")
    page.select_option("#tableMode", "Paired effects")
    page.reload()
    assert len(measure()) == 18 and export("manifest")["rows"] == measure()
    page.select_option("#panel", "Rate and depth")
    for seed in ("4201", "4202", "4203"):
        page.select_option("#sample", seed)
        page.reload()
        assert page.input_value("#sample") == seed
        rows = measure()
        assert len(rows) == 12 and {r["seed"] for r in rows} == {int(seed)}
        assert {(r["K"], r["peak_lr"]) for r in rows} == {
            (k, lr) for k in (1, 2) for lr in (0.00055, 0.0001375)
        }
        assert [int(r["fresh"]) for r in export("csv")] == [r["fresh"] for r in rows]
        assert export("manifest")["rows"] == rows
    page.reload()
    assert page.input_value("#panel") == "Rate and depth"
    for i, field in enumerate(("fresh", "exact")):
        chart = page.locator("svg.plot").nth(i)
        points = chart.locator("circle").evaluate_all(
            "(els)=>els.map(el=>[Number(el.getAttribute('cy')),el.dataset.measure])"
        )
        assert len(points) == 12
        limit = max([12, 40][i], max(r[field] for r in rows))
        for (cy, slug), row in zip(points, rows, strict=True):
            assert slug == "rate/" + row["candidate"]
            assert abs(cy - (205 - 165 * row[field] / limit)) < 1e-6
        assert "NaN" not in chart.evaluate("e=>e.outerHTML")
    page.screenshot(path=proof / "rates.png")
    page.locator("circle").first.focus()
    page.keyboard.press("Enter")
    assert "peak rate 0.00055" in page.inner_text(
        "#evidence"
    ) and "ascii.lookup" in page.inner_text("#evidence")
    page.select_option("#panel", "P4 training")
    assert len(export("csv")) == 9
    page.select_option("#sample", "4203")
    assert [r["exact"] for r in measure()[2::3]] == [26, 0, 22]
    assert export("manifest")["rows"] == measure()
    page.screenshot(path=proof / "p4.png")
    page.locator("circle").first.focus()
    page.keyboard.press("Enter")
    assert "ascii.lookup" in page.inner_text("#evidence")
    page.click("#reset")
    page.click("[data-view=history]")
    assert len(export("csv")) == 2 and "4203 excluded" in page.inner_text("#screen")
    page.select_option("#archivePanel", "Matrix")
    assert len(export("csv")) == 51
    page.select_option("#archivePanel", "Lookup")
    assert export("csv")[1]["constant"] == "255" or measure()[0]["constant"] == 255
    page.click("[data-view=map]")
    assert len(export("csv")) == 115
    page.fill("#query", "100")
    assert len(measure()) == 1 and measure()[0]["id"] == 100
    page.fill("#query", "089")
    assert len(measure()) == 1 and measure()[0]["category"] == "Digit sum"
    page.fill("#query", "")
    page.select_option("#family", "Compiled neural circuits")
    assert len(measure()) == 15 and len(export("csv")) == 15
    page.select_option("#milestone", "I")
    page.reload()
    assert len(measure()) == 15 and all(x["stage"] == "I" for x in measure())
    page.select_option("#milestone", "B")
    assert not measure()
    page.click("#reset")
    page.fill("#query", "115")
    assert measure()[0]["id"] == 115 and "overlap" in page.inner_text("#screen")
    page.fill("#query", "116")
    assert not measure()
    page.fill("#query", "61")
    assert len(measure()) == 1 and "Immutable bit-level" in page.inner_text("#screen")
    page.reload()
    assert (
        page.input_value("#query") == "61" and export("manifest")["rows"] == measure()
    )
    page.click("[data-goto='68']")
    assert measure()[0]["id"] == 68
    page.fill("#query", "<img src=abc>")
    assert page.is_disabled("#csv") and not page.locator("img").count()
    page.click("#reset")
    page.select_option("#section", "Agency")
    assert len(measure()) == 12
    page.click("#reset")
    page.fill("#query", "recurrent")
    page.screenshot(path=proof / "map.png")
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.set_viewport_size({"width": 1380, "height": 980})
    page.click("#reset")
    page.click("[data-view=compare]")
    page.click(".filters details summary")
    page.select_option("#hardware", "GPU")
    assert "No measurements" in page.inner_text("#screen")
    assert page.is_disabled("#csv")
    page.click("#reset")
    page.select_option("#status", "Partial")
    assert "No measurements" in page.inner_text("#screen")
    page.click("#reset")
    assert page.evaluate("safeCSV('=1+1')").startswith("\"'")
    page.pdf(path=proof / "print.pdf", print_background=True, format="A4")
    page.set_viewport_size({"width": 390, "height": 844})
    page.screenshot(path=proof / "phone.png")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.goto((root / "atlas.html").as_uri())
    assert page.locator("select option").count() == 15
    before = page.input_value("select")
    page.keyboard.press("ArrowRight")
    assert before != page.input_value("select")
    assert not errors, errors
    browser.close()
print(
    "PASS offline Chromium, keyboard, measurements, matched CSV, JSON, empty filters, print and mobile, old atlas"
)
