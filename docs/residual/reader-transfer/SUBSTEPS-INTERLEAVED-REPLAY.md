# Continue the interleaved readers

Follow the [fixed comparison](SUBSTEPS-INTERLEAVED-EXTENSION.md).
The [draw stream](../../../sss/suites/ascii_school/reader_interleaved.py),
[adapter](../../../sss_integration/reader_interleaved.py) and
[reducer](../../../tools/residual/reader_interleaved.py) are from
`7a3542c`. The six readers start at the matching 49,152 checkpoints.
The published summaries suffice to check counts and clocks. Running
the continuation also requires the verified weights, optimizer and RNG
state, private run folder and archive receipt for each parent.

## One block per launch

Read `schedule()` in order. Finish packet 7612 through 7614, then
sequence 7612 through 7614 at 61,440. At 73,728 reverse the order and
use each reader's own 61,440 checkpoint. Keep the original deterministic
FP32 stack and [update code](../../../sss_integration/reader_substeps_compare.py).
Use a guarded exclusive allocation and an empty destination per attempt.
Each input stream supplies two identical copies of the verified parent.
The first restores the boundary. The second rolls back the split test
before the measured updates. The checkpoint stream goes to a separate
archiver that verifies the byte count and checksum and reads the bytes
back. Supply the two open descriptors and the prior checkpoint hash.

```sh
python -B -m sss_integration.reader_interleaved "$NEW_DIR" "$SEED" "$ARCH" "$END" \
  --source-fd "$SOURCE_FD" --parent "$PRIOR_DIR" --receipt "$PRIOR_RECEIPT" \
  --pin "$PRIOR_SHA256" --checkpoint-fd "$SINK_FD"
```

Require agreement with the parent assessment and its order prefix,
the optimizer step, the split proof and the first two measured updates.
Inspect the save and independent readback before accepting any block.
Each receipt has the SHA-256, byte count and elapsed archive seconds
in that order. Never replace partial attempts.

## Reduce the accepted blocks

Name each report `compare-SEED-ARCH-interleaved-END.json` in
`docs/residual/reader-transfer/paired/substeps/`. Use the unreduced
prior folder to count changes on the same starts. Keep the membership
lists private. Check the resulting aggregate against the prior report.

```sh
python -BS -m tools.residual.reader_interleaved "$REPORT" "$PRIOR_REPORT" \
  --source "$NEW_DIR" --earlier "$PRIOR_DIR" --receipt "$NEW_RECEIPT"
python -BS -m tools.residual.reader_interleaved "$REPORT" "$PRIOR_REPORT"
```

## Audit the elapsed time

For each accepted dispatch keep a private log named like the report
with suffix `.log`. Keep UTC stamps with nine fractional digits just
before the transfer and after verified readback. Between the two marks
the verification line gives `Verified`, the report stem (including any
`-retryN`), checkpoint hash, bytes, archive seconds, run seconds,
training seconds and peak allocated bytes. Use the unrounded values.
If the first block retried, supply the original UTC start using
`--first-attempt`. Set `END` to 61440 or 73728. Use a new output folder
for each horizon. The second wave check includes the entire first wave.

```sh
python -BS -m unittest sss_tests.test_reader_interleaved sss_tests.test_reader_interleaved_cost
python -BS -m tools.residual.reader_interleaved_cost "$END" "$OUT" --logs "$LOGS"
python -BS -m tools.residual.reader_interleaved_cost "$END" "$OUT"
```

The [timing check](../../../tools/residual/reader_interleaved_cost.py)
binds each log to the verified reader, training time and archive receipt.
It exports relative times. Per-block speed counts 98,304 practice examples
including repeats over the verified launch interval. The cumulative rate
includes all intervening gaps, even time spent on other work or retries.
Initial resource checks before the first dispatch and the final offline
audit fall outside that interval. Archive relay can overlap the save.
Do not add the relay interval to the wall time. Compare retained groups
separately from raw practice throughput.
