# Do answers improve after practice accuracy gets high?

**Practice improved. Reliable answers on new graphs never appeared in these four runs.** At update 768 the taught model answered 83 of 768 practice problems. Each branch kept learning until update 12,288 regardless of loss. None solved a single complete validation group at any reading. Each group requires the original and seven edits to be right, including the stop token.

[Protocol](PROTOCOL.md) · [Measurements](runs.jsonl) · [Trainer](../../../../sss_integration/structured_delayed.py) · [Audit](../../../../tools/residual/audit_structured_delayed.py) · [Tests](../../../../sss_tests/test_structured_delayed.py) · [49,152-update follow-up](POST-FIT.md)

![Learning curves comparing practice answers, original validation performance, auxiliary lookup and complete groups](learning.svg)

## What persisted after removing hints?

The hints supervise source, relation and row selection during training. No hints enter the ordinary evaluation inputs, even while teaching continues. When the hints stopped after update 768, the helper went from 48/48 fully correct groups to 0/48 by the next measurement at 1,152 in both branches. Neither recovered a complete lookup group. This shows a loss of reliable lookup through the existing helper. It does not establish that the underlying representation forgot the fact.

| Hints after 768 | AdamW history | Practice at 9,216 | Practice at 12,288 | First ≥95% | Final original answers | Final helper groups | Final answer groups |
|---|---|---:|---:|---:|---:|---:|---:|
| Continue | Keep | 663 | 761 | 12,288 | 6 | 48 | 0 |
| Remove (full fine-tuning) | Reset | 736 | 733 | 9,216 | 4 | 0 | 0 |
| Remove | Keep | 726 | 655 | Never | 4 | 0 | 0 |
| Continue | Reset | 745 | 669 | 9,216 | 1 | 48 | 0 |

Practice counts are out of 768. Validation counts are out of 48. The first observed 95% crossing needs 730 correct. Only full fine-tuning sustained this at two consecutive readings. The first crossing for continued teaching with optimizer history came at the last reading and awaits confirmation.

* **Regression occurs with hints too.** Removing hints and keeping optimizer history cost 71 practice answers between the last two readings. Keeping hints and resetting the optimizer cost 76. The four paths start at the same weights. A single training trajectory cannot isolate a general effect of removing hints.
* **The helper and generator diverged.** Keeping hints led to perfect final lookup on both paths. The ordinary prompt attention ranked the support row first on only 2 and 4 of 48 original queries respectively. Even with continuous teaching and preserved optimizer history, changing only row order changed 43 of 48 generated answers.
* **Checking a rule requires edited examples.** A constant response gets four originals right. The independent solver and both trained single-record copy controls passed 48 groups. Blind, constant, changing-wrong and permuted-evidence controls passed zero at the endpoint. The 24-record generator never demonstrated a transferable answer rule here, so we cannot time its loss after teaching stopped.

The [follow-up](POST-FIT.md) preserves both main paths to take further measurements after high practice fit. A no-hints run from initialization and changes in when hints appear require separate comparisons.

## Design and limits

One 30,451,712-parameter packet model, seed 7310. Use the same 768
practice graphs and the same 48 development families with eight variants
per family throughout. The arms reproduce the model trained with
intermediate supervision through update 768, including its earlier
measurements. After the fork they see identical batches for 11,520
more updates each. Each full path consumes 98,304 examples and
9,830,400 input positions including the prefix. The endpoint is fixed
at 128 passes over practice. We used the same data, labels, architecture,
learning rate and regularization. The two interventions are whether to
remove intermediate hints and whether to reset the optimizer.

Here, ordinary full fine-tuning starts from a trained packet model. All
parameter tensors are trainable. Only the answer and stop token have
loss weight after the switch. The auxiliary head has no direct answer
gradient. Its inputs can change under training and its weights can
move under weight decay or carried optimizer moments. A decline in
locator accuracy could reflect either source. The ordinary generation
path never routes through that auxiliary prediction directly. The
[separate study of the read operation](../locator/README.md) tests
that distinction. The [sequence comparison](../delayed/PROTOCOL.md)
has a separate design.

A prediction counts only through stop. Strict success requires the
original and every meaningful and irrelevant edit to be right. Group
members share evidence. These 48 families were used for development
throughout, with no protected test access or checkpoint selection.
These trajectories support descriptive comparisons for one seed.
They cannot rank training methods or establish a universal training
horizon. The question of later transfer remains open.

## Reproduction

Use the [initial study environment](../README.md). The protocol and
runner were fixed before training and published with tests in
`b9d79d2`. Measurements include separate practice loss, auxiliary
loss, update norm, training time, elapsed time, peak allocation, paired
edits, gains and losses. The initial continuation attempt yielded to
other work during its final interval. All 11 recorded states through
9,216, scores, private pass masks and losses reproduced exactly on
replay. Timing and allocation are excluded from those equality checks.
Use one completed trajectory per branch. No extra training exposure
or independent observations are credited for replay.

```sh
python -BS -m tools.residual.audit_structured_delayed
python -BS -m unittest sss_tests.test_structured_delayed
python -B -m unittest sss_integration.test_structured_delayed
for branch in continue full_ft loss_only restart_taught
do
    python -Bu -m sss_integration.structured_delayed "$OUT/$branch.jsonl" "$branch" --device cuda
done
```

Use a new private output directory. Keep raw results with the run owner.
The public audit checks the aggregate against the calibration and the
control criteria. The publication reducer also verifies the original
interruption against the repeated run.
