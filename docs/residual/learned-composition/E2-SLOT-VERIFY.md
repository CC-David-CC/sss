# Verify learned instruction selection on the frozen readers

The [registered comparison](E2-SLOT-LEARNING.md) teaches the controller
which instruction to read. The [live test](E2-SLOT-ONLINE.md) asks
whether it can still choose the next instruction when the reader must
actually produce the intermediate symbol. The [earlier experiment](E2-POSITION-REPLAY/README.md)
supplied the instruction positions at evaluation. Those results cannot
establish that a controller learned to select them.

## Inputs and execution

Use the [original banks and reader replays](REPRODUCE.md), including the
unchanged edits, split assignments and grader. Freeze the reader
at 49,152 and the two controllers from the same treatment history at
9,216 and 12,288. The [pair registry](slot-pairs.json) identifies the
matched training runs. Each input receipt must already be sealed and
independently witnessed. Hash the exact bytes of the two step receipts
in ascending update order. The controller path is the parent directory
of the run named by the treatment digest.

Use [the live runner](../../../sss_integration/learned/slot_live.py) at
`235c8a8` with its original source manifest. Reader indices 18, 19 and 20
correspond to seeds 7612, 7613 and 7614. For each, inspect validation
and fresh separately. Inspection checks identities and prepares no
device allocation.

```sh
python -B -m sss_integration.learned.slot_live "$INDEX" "$ANCHORS" "$PANEL" \
  --policies "$POLICIES" --receipts "$STEP_9216" "$STEP_12288" --inspect
```

For an actual run the existing resource owner binds the returned identity,
source and metadata digest to one exclusive allocation. The same command
without `--inspect` takes `--fraction .12`, the existing `--grant`,
`--folder`, `--metadata`, `--root` and an open read-only checkpoint
descriptor via `--source-fd`. The runner checks the model and RNG before
returning. Keep the six completed ledger directories private. Do not
substitute a score from the cached reader for a missing live run.

## Check the full grid

The [aggregate checker](../../../tools/residual/learned/slot_live_report.py)
uses the standard library. It validates the original source, reader,
panel, model and receipt identities against the completed ledger.
It joins the [action-only results](E2-ONLINE/README.md) by seed and panel.
It rejects a missing or repeated allocation, a change of controller
between panels, inconsistent retention or a mismatch in call accounting.
The first invocation creates the aggregate. Repetition checks its contents.

```sh
python -BS -m unittest sss_tests.test_live_slot_report
python -BS -m tools.residual.learned.slot_live_report "$OUTPUT" \
  "$V7612" "$F7612" "$V7613" "$F7613" "$V7614" "$F7614"
```

For each order, the retained count is the intersection of strict
successes at both updates. The familiar count sums AA, AB and BB.
BA was absent from training. The difference uses the action-only
controller on the very same reader and panel. The supplied loop is a
single-reading positive control. The cyclic key change is a negative
control and has its own two-reading intersection. The threshold flag
covers the taught controller's unchanged-key counts only. Interpret it
alongside the control results, trace checks and paired practice audit.

Setup precedes evaluation. Evaluation already includes the census,
four live executions and four cached replays. Execution time is part
of elapsed time for each pass. Count the census once in device calls
and keep cached lookups separate. The [synthetic tests](../../../sss_tests/test_live_slot_report.py)
exercise both passing and failing inputs without loading any model.
