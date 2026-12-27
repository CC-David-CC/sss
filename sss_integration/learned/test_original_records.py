"""Read only synthetic manifests. Never load a published count in place of a private flag."""

from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.records import digest, file_sha256
from ..reader_substeps_compare import write_row
from ..reader_substeps_fields import read_frame
from .replay import checked_index, read_parent


class OriginalRecords(unittest.TestCase):
    def test_manifest_formats(self):
        for ix in [0, 1, 12, 18, 19, 20]:
            entry, config = checked_index(ix)
            with self.subTest(arm=entry["schedule"], seed=entry["seed"]), TemporaryDirectory() as folder:
                root, path = Path(folder), Path(folder)/"run.json"
                masks = dict(familiar={"groups": [1, 0]}, omitted={"groups": [0, 1]})
                scores = {"fresh": {"native": {"cells": masks}}}
                rows = [dict(scores=deepcopy(scores), step=step, model="c"*64) for step in config["steps"]]
                original = dict(rows=rows, design=config, peak=1234)
                raw = BytesIO()
                torch.save(dict(run=original, design=config, model=rows[-1]["model"], cursor=rows[-1]["step"]), raw)
                pin = sha256(raw.getbuffer()).hexdigest()
                size = raw.tell()
                original.update(sha256=pin, save_s=3., elapsed=22.)
                expected = dict(entry, model=rows[-1]["model"], checkpoint=pin)
                record = deepcopy(original)
                if entry["schedule"] != "p4_fields":
                    for row in rows:
                        write_row(root, row)
                    record["row_digests"] = [digest(r) for r in record.pop("rows")]
                path.write_text(json.dumps(record))
                hash_ = file_sha256(path)
                verified = read_parent(root, hash_, expected, config)
                self.assertEqual(verified, original)
                raw.seek(0)
                state = read_frame(raw, pin, size, verified, True)
                self.assertEqual(state["run"]["rows"][-1]["scores"], scores)
                with self.assertRaises(ValueError):
                    read_parent(root, hash_, expected, dict(config, order="b"*64))
                changed = deepcopy(verified)
                cc = changed["rows"][-1]["scores"]["fresh"]["native"]["cells"]
                cc["omitted"] = {"membership": dict(n=2, strict=1)}
                raw.seek(0)
                with self.assertRaisesRegex(ValueError, "Parent observation"):
                    read_frame(raw, pin, size, changed, True)
                path.write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    read_parent(root, hash_, expected, config)
