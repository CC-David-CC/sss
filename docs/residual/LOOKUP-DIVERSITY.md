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

For the proposed 16- and 64-round checkpoints, the primary efficiency measure
is the number of panel items wrong at the parent, correct at round 16 and still
correct at round 64, divided by the arm's cumulative elapsed cost through round
64. This measures retention at two observations; it does not claim continuous
correctness between them. The [retained-fresh reducer](../../sss/suites/ascii_school/retained_fresh.py)
also reports parent answers retained at both checkpoints, net change, losses,
and paired treatment-only and control-only gains for each skill. It requires
complete boolean outcomes for all 168 items and a positive measured cost;
missing assessments cannot become failures or passes. Show the three paired
seed effects and an uncertainty interval, and report frozen losses and fresh
accuracy on the other 20 skills alongside the primary measure. Continue both
arms through the planned longer checkpoint even if the short screen or token
loss is unfavorable; no research screen changes promotion criteria.

Measure generation, selection, startup, training, assessment, saving and
recovery for each arm, including a documented allocation of shared setup costs;
record archive time separately and report both training tokens and elapsed time.
Retain a matched unchanged control through the longer
window and do not infer a ceiling from slow progress or rising validation loss.
The existing prompt guard can now check explicitly supplied generated lessons
with `validate_lessons`, including protected prompt substrings anywhere in the
consumed transcript. This uses the host's frozen skill tree and existing
checker, rather than an ID-only substitute. The original materialization path
uses the same check. Synthetic tests cover both validation and blind fixture
prompts; they do not evaluate the actual blind suite.

The [schedule builder](../../sss/suites/ascii_school/lookup_plan.py) constructs
both arms before scoring, keeps per-round cursor states for restart checks, and
forms the union of all three seeds' practice exclusions. The optional
[panel builder](../../sss_integration/lookup_panels.py) then creates one
repeated fresh panel and disjoint rotating fresh panels from that union. It
checks panel digests and applies the same transcript-substring guard to every
planned lesson against the fresh questions, without passing their answers to
training. A [contract helper](../../sss_integration/lookup_contract.py) seals
the source revision, seed-specific parent identities, plan digests, exclusions
and panel digests without storing examples in the receipt. It refuses overwrite
and detects changes. The verifier reconstructs and audits the contract before a
caller resumes. These components passed synthetic-bank tests; the actual
three-seed plans have not been sealed and no training runner enforces them yet.

## Storage preflight

The [history-view helper](../../tools/residual/history_view.py) checks an
independent, read-only parent manifest and creates links to its historical
round directories plus a separate read-only baseline copy. It never links or
copies a checkpoint. All three round-3072 parent views were checked against
their manifests, and each view replayed the full history through the existing
receipt reader with the expected final candidate. The three views occupied
37,986,304 allocated bytes in the first preflight. The exact cost depends on
the filesystem.

A history view is a local convenience, **not** an independent archive or a
complete training fork. A runner must recheck its view and parent, mount the
parent read-only, save independent checkpoint files, and leave the original
history untouched. A future delta archive must bind its parent manifest and
contain independent new records and checkpoint files. Restore and verify it
against the separately archived parent before relying on it for restart. Do
not archive absolute history links as a substitute for the underlying data.

The [fork preparation helper](../../sss_integration/lookup_fork.py) uses the
existing checkpoint loader and writer, binds a sealed study contract and makes
an independent checkpoint. It compares every copied model and optimizer value
with the parent and checks the checkpoint sidecar, branch metadata, source
history and disk reserve. Its parent-validation path verified all three real
round-3072 parents. Separate small synthetic tests exercised creation, source
independence and rejection of altered optimizer state or receipts; those tests
mocked model reconstruction and historical scoring. No real study fork has yet
been created, and the helper does not train or prove that the contract's panels
were audited. A runner must reconstruct and verify the contract before use.

The [resume verifier](../../sss_integration/lookup_resume.py) checks the
reconstructed contract, sealed parent, independent checkpoint and pointer,
planned lesson and fresh-panel identities, cursor state, candidate weights,
optimizer steps, and frozen protection state at a committed boundary. It
rejects a newer uncommitted round rather than counting it. Its protection-state
reconstruction matched all three real round-3072 parents. Small synthetic tests
exercise changed selections, panels, cursors, budgets and uncommitted rounds;
the boundary test mocks contract regeneration, model reconstruction and
historical scoring. It has not verified a real post-training restart, rerun
model inference or measured end-to-end costs.

The current preflight has no continuation runner, actual three-seed
fresh-panel audit, real fork replay, verified split restart or tested three-seed delta archive.
All are required before training. The caller must verify the declared source
revision and each actual parent checkpoint; putting their digests in a receipt
alone does not do so. Preserve existing promotion rules and keep blind tests
sealed.
