# Choosing examples from a saved coding session

The shared SSS skill `code.session_lessons` asks a model to decide which edits
should become training examples and exactly which earlier messages each
example needs. The [generator and grader](../../sss/session_lessons.py)
work on text. The [software tests](../../sss_tests/test_session_lessons.py)
check the grader. [Measured model results](round16.json) are separate.

## Example

A user asks for `x+44`. The first edit returns `x+45` and fails. A second
edit returns `x+44` and passes. The log includes a private draft.

```text
M f21.py U x+44
F f21.py A return x+45
J f21.py T F FAIL
K f21.py private prior draft
N f21.py A return x+44
C f21.py T N PASS
```

The correct plan is `MFJ>N`. Keep the request, failed attempt and failure
message as context. Train only on the corrected edit N. Leave out K.
The later check C establishes that N passed and stays outside the input.
If C refers to an older edit, the correct plan here is `-`.

Each event has a unique ID, file, role and text. U requests an exact return
expression. A proposes an edit. T reports a result referencing an edit.
Use all earlier public events of the same file, in order. Select a matching
edit only with a public pass for its own ID before the next edit of that
file. Separate multiple plans with commas in edit order. The grader checks
the whole answer exactly. A forward replay builds the reference and a
second check inspects each candidate's history and later evidence.

## Run the shared test locally

```sh
python -m sss exercise --skill code.session_lessons --gate transfer_recovery --reference
python -m sss bench session-lessons practice
python -m sss bench session-lessons prompts > prompts.jsonl
python -m sss bench session-lessons score --model MODEL_REVISION replies.jsonl
python -m sss bench session-lessons prompts --choice > choices.jsonl
python -m sss bench session-lessons score --choice --model MODEL_REVISION choices-replies.jsonl
```

Give each model just the prompt text. Keep the ID for joining results.
For each ID return one line like `{"id":"<original id>","answer":"MFJ>N"}`.
Use a JSON null for unavailable inference. Missing, extra and duplicate IDs
invalidate a report. A completed wrong answer counts as a failure. The
exit code is zero for a complete pass, one for wrong answers and two for
unavailable responses. Use the same panel digest and inference mode for
comparisons. Keep the model revision, inference settings and raw responses
locally. Show unsupported models explicitly.

The development panel uses seed 20261225 and four sessions in each gate.
The independent gate covers one file. Composition interleaves two files.
Recovery tests failed edits, stale checks and private feedback. Eight
sessions have usable examples and four require abstention. Always
abstaining earns 4/12 and zero extractions. The separate easier choice
probe asks which of two edits passed. It swaps the two verdicts and
changes the order of the test results independently. Require all four
answers in each group. Always choosing A earns 16/32 and zero groups.

The shared [foundation evaluator](../../sss/evaluation.py) accepts this
skill for any configured model profile. It retains its own frozen seed,
sample counts and qualification criteria. Treat the 12 public cases as
development only. Use a new frozen panel for independent evaluation.
Keep practice, development and qualification separate. The historical
[Mixed66 membership](../../sss/mixed66_snapshot.py) and [ASCII Level 0](../ASCII-LEVELS.md)
stay fixed. The expanded foundation graph and implementation have new IDs.
Use the original code revision for older frozen packs.

## First 30.48M measurements

Nine 30.48M checkpoints used the same development prompts without
additional practice. Each completed 16 training rounds from scratch.
All used three forward passes, with three seeds per training window.
The [original comparison](../residual/t3-lookup-v1/README.md) covered
credit through one or three passes. The follow-up added two passes
of credit. The first six checkpoints motivated the easier diagnostic.
Both panels were fixed before testing the three follow-up checkpoints.
Each scored 0/12 on the full plans, including 0/8 extractions and 0/4
abstentions. Each scored 16/32 forced choices and 0/8 groups. None got
both versions right when the verdicts swapped in the original order.
These are nine checkpoints on the same cases. They show no reliable use
of passing evidence here. They cannot isolate the effects of language,
format, context length and training exposure.

The [ASCII adapter](../../sss_integration/session_lessons_t3.py) uses
CPU FP32. It scores causal argmax with correct prior tokens through the
answer stop. For the easier probe it compares the next A and B logits,
counting ties as misses. Report forced choice separately from free replies.

```sh
python -m sss_integration.session_lessons_t3 "$COPIES" --k 1 2 3
python -m sss_integration.session_lessons_t3 "$COPIES" --k 1 2 3 --choice
```

Use owner-verified read-only round-16 copies in `SEED-K/slot0.pt` with
their `slot0.sha256` files. The public [evidence check](../../sss_tests/test_session_results.py)
binds the panels and model identities. Rerunning inference needs the weights.

## Scope

All examples here are synthetic. The practice command reconstructs text
spans and marks just the verified target for learning. It never executes
a proposed edit, exports a real session, authorizes training or updates
weights. Real captures still require owner approval, independently verified
evidence and the appropriate model renderer. The eight [MiniCPM compatibility
checks](../../sss_integration/test_bw_action_practice.py) require the actual
[BranchWrite and PCC setup](../BW-ACTION-PRACTICE.md) and a local qualified
GGUF. Run them with `SSS_BW_ACTION_MODEL` set and
`bash scripts/check_local.sh --bw-action`.
