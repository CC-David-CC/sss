from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree.ElementTree import fromstring

from tools.residual.reader_context_cues import (
    ARMS, BASE, END, PREFIX_STEPS, SAVES, SCHEMA, chart, check_run, detail, enrollment,
    matched, render, report,
)

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


def dummy(arm):
    """Report fixture only. Reuse real clocks and the original training order."""
    data = json.loads((ROOT/"depth-rtx-12288/7612-grouped-open8.json").read_text())
    data["design"].update(schema=SCHEMA, cell="local-"+arm, cue=deepcopy(enrollment(7612, arm)))
    data["seals"] = []
    previous = False
    for row in data["rows"]:
        step = row["step"]
        if step in SAVES:
            data["seals"].append(dict(step=step, sha256=data["checkpoint"] if step == END else f"{step:064x}",
                                      model=row["model"], elapsed_s=row["train_s"]+row["eval_s"]+step/100,
                                      save_s=0.1))
        if step in PREFIX_STEPS:
            keys = {"0", "1", "3", "7"}
            if step == END:
                keys.update(["2", "4", "5", "6", "labels", "blocked", "no_answers", "reverse"])
                keys.update(f"other{i}" for i in range(1, 8))
            row["cue"] = {}
            for key in keys:
                success = 4 if key not in ("0", "blocked", "no_answers") else 0
                result = dict(anchor=success, answers=success, keys=success,
                              shared_answers=success, shared_keys=success, answers_changed=success,
                              keys_changed=success, swapped=0, strict=success, stops=96, tables=48,
                              nll=1.4)
                if key not in ("0", "1"):
                    result["vs_one"] = dict(kept=success, gained=0, lost=4-success, neither=44)
                if key == "7" and previous:
                    result["vs_previous"] = dict(kept=4, gained=0, lost=0, neither=44)
                row["cue"][key] = result
            previous = True
    return data


def baselines():
    folder = ROOT/"depth-rtx-12288"
    return {(7612, c): json.loads((folder/f"7612-{c}.json").read_text()) for c in BASE}


class CueReport(unittest.TestCase):
    def test_matching_and_display(self):
        data = [dummy(arm) for arm in ARMS]
        sources = baselines()
        grid = matched(data, sources)
        self.assertEqual(len(grid), 4)
        self.assertIn("|4|4|4|4|", report(grid))
        self.assertIn("Pending", report(grid))
        self.assertIn("unknown", detail(grid))
        for page in (report(grid), detail(grid)):
            width = None
            for line in page.splitlines():
                if line.startswith("|"):
                    width = width or line.count("|")
                    self.assertEqual(width, line.count("|"))
                else:
                    width = None
        self.assertTrue(fromstring(chart(grid)).tag.endswith("svg"))
        data[0]["rows"][0]["model"] = "c"*64
        with self.assertRaisesRegex(ValueError, "Unequal"):
            matched(data, sources)

    def test_render_snapshot(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/"cue-rtx-12288"
            folder.mkdir()
            controls = root/"depth-rtx-12288"
            controls.mkdir()
            for (_, cell), run in baselines().items():
                (controls/f"7612-{cell}.json").write_text(json.dumps(run))
            (folder/"7612-local-explicit.json").write_text(json.dumps(dummy("explicit")))
            render(folder, False)
            render(folder)
            with self.assertRaises(FileExistsError):
                render(folder, False)
            (folder/"cues.svg").write_text("changed")
            with self.assertRaisesRegex(ValueError, "differs"):
                render(folder)

    def test_contrasts_and_scope(self):
        base = dummy("latent")
        for change in (
            lambda d: d["design"]["cue"].update(hidden_packs=0),
            lambda d: d["design"].update(order="e"*64),
            lambda d: d["design"].update(cell="grouped-open8"),
            lambda d: d.update(flags={}),
            lambda d: d["rows"].pop(),
            lambda d: d["rows"][-1]["cue"].pop("other4"),
            lambda d: d["rows"][-1]["cue"]["0"].update(answers_changed=1),
            lambda d: d["rows"][-1]["cue"]["no_answers"].update(keys_changed=2),
            lambda d: d["rows"][-1]["cue"]["7"].update(nll=float("nan")),
            lambda d: d["rows"][-1]["cue"]["7"].update(strict=3),
            lambda d: d["rows"][-1]["cue"]["1"].update(swapped=44),
            lambda d: d["rows"][-1]["cue"]["7"]["vs_previous"].update(gained=1),
            lambda d: d["rows"][-1]["cue"]["blocked"].update(answers=1),
            lambda d: d["seals"][1].update(elapsed_s=0.1),
            lambda d: d["seals"][-1].update(sha256="f"*64),
        ):
            record = deepcopy(base)
            change(record)
            with self.subTest(line=change.__code__.co_firstlineno), self.assertRaises(ValueError):
                check_run(record)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            matched([base, base], baselines())
        with self.assertRaisesRegex(ValueError, "Missing parent comparison"):
            matched([base], {})

    def test_published(self):
        for folder in ROOT.glob("cue-rtx-*"):
            render(folder)
