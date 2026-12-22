# Lookup distractor diversity: preflight, not a training result

The round-3072 models had [low fresh lookup accuracy and repeated the small
lookup practice pool](dense3072/README.md#lookup-practice-and-query-sensitivity).
Changing requested questions on needle tables previously [reduced present-value
retrieval](needle-784/README.md), and [six-row attention supervision](ROWS.md)
missed its negative-control gate. Those results make a different, controlled
practice contrast worth testing; they do not establish that this intervention
will help.

The new [training-only transformation](../../sss/suites/ascii_school/lookup_diversity.py)
keeps the requested key, its row position, target value, answer bytes, tool
declaration, transcript length and supervised mask. It deterministically
replaces the other five keys and values. The target value is still drawn from
the original practice lesson, so this varies **context**, not every component
of the example. It does not use a model, choose a curriculum or inspect an
evaluation. A supplied set of protected and already-used prompt IDs causes a
collision to fail rather than silently retry.

On the pinned practice bank, the [preflight](../../tools/residual/lookup_diversity_preflight.py)
checked all 1,152 lookup lessons at each of two round numbers: 2,304 generated
prompts, including 1,152 with and 1,152 without a tool declaration. None had
the ID of an original practice or frozen-validation prompt, and no generated
prompt repeated. The generator verified the oracle, lengths, masks and target
bytes. The aggregate generated-ID digest was
`53e38944bb837aaf9dbfa49b120d4ae550f983f745bcc5ef493e6df2a381ac3f`.
This check did not open blind records, test all protected-token substrings or
prove non-overlap with future fresh panels. It is **not** permission to train
on unverified examples, a model result or a promotion decision.

```sh
python -B -m unittest sss_tests.test_lookup_diversity tools.residual.test_practice_exposure
python -B -m tools.residual.lookup_diversity_preflight "$BANK" 3073 3074
```

## Proposed matched comparison

Before dispatch, freeze a complete protocol and implement the missing runner,
restart and receipt checks. Fork each of the three verified round-3072 model
and optimizer states into two arms. The control repeats the original lookup
lessons; the treatment replaces only the five distractors for the same chosen
lookup lessons. Use one fixed, precomputed selection schedule per seed for both
arms so model outcomes cannot change their subsequent lesson order. Preserve
every other skill's selected lessons, batch positions, target tokens, masks,
update count, optimizer and rate. Verify the entire selected lesson sequence,
token counts, source checkpoint and optimizer state, not just aggregate counts.
If fixed selection differs from the historical adaptive continuation, neither
arm estimates the effect of changing adaptive selection by itself.

Compare 16 rounds initially, with a predeclared longer continuation to test
delayed learning. Assess all 21 skills on the same fresh panels in each pair,
and track frozen gains, losses and retained items. To measure *retained fresh*
answers, create a separate held-out panel before training and score the same
items at the parent and later checkpoints; report newly gained answers that
remain correct at a subsequent checkpoint. Do not use those answers or scores
to choose practice or train a controller. Keep familiar, frozen, rotating fresh,
repeated fresh and blind panels distinct. Specify uncertainty at the seed and
table level, not by treating repeated rounds as independent seeds.

Measure generation, selection, startup, training, assessment, saving and
recovery for each arm; record archive time separately and report both training
tokens and elapsed time. Retain a matched unchanged control through the longer
window and do not infer a ceiling from slow progress or rising validation loss.
The current preflight has no continuation runner, blind-overlap guard, complete
fresh-panel exclusion proof, verified restart or storage-safe three-seed
archive. All are required before training. Preserve existing promotion rules
and keep blind tests sealed.
