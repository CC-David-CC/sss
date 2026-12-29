# Reproducing the composition comparisons

Use the [locked design](PLAN.md), [reader register](parents.json) and [data identities](banks.json). These instructions assume a private directory with a valid, time-limited allocation and verified inputs. They create no worker or reservation. Never run tests or training in a shared checkout. Public reports contain hashes and aggregate scores. Native replay needs the registered private checkpoints. There is no way to infer the responses from the original score totals.

## Provenance

| Reader group | Historical training code | Composition requests seen |
|---|---|---:|
| Direct 36,864 and 49,152 | `9b093bd7668b8120c01a9e339f81c6b3cb78cff3` | 294,912 and 393,216 |
| Staged 36,864 and 49,152 | same comparison source after 12,288 value and 12,288 field updates | 98,304 and 196,608 |
| Staged 61,440 and 73,728 | same base with the two-file extension at `b32d29ba6bcc1e8d859531fb38aebfd9b6450992` | 294,912 and 393,216 |
| Field-only 49,152 | `e895587fcb84ad53b1fb289b174c3006805426e8` with the earlier value prefix | 0 |

All 21 model identities have 30,451,712 parameters. The shared architecture has eight 512-wide packet blocks with eight heads of dimension 64, feed-forward width 1,792, a tied 32-symbol embedding, 24 record positions and four supervised stages. Reads use the last stage. A 99-symbol request includes the addressed key, relation, 24 four-symbol records and one field prompt. The second program token on native composition is a separate input. A stopped answer takes two free generations. The key symbols occupy 0–11, relation tokens 12–13, values 14–25, ASK 26, STOP 27, mask 28 and field prompts 29–30. The two ordinary tasks and all controlled tasks share these meanings.

The original task, model, optimizer and inference definitions are unchanged at the pinned replay revision. Check the original training receipts for each one. The practical differences among historical commits are the schedule and checkpoint drivers. An extended or switched driver alone does not identify the training history.

Use a single archive of the frozen base plus its signed-off study files. Record the actual tree digest printed by the adapter. A release checkout with later unrelated Python files need not have the same source digest. Reuse an exact verified snapshot for a replay. Stop on any mismatched identity. Never substitute another history with a matching step count.

### Assemble the exact inference trees from published commits

The replay and policy adapters use different Python files. For each new private directory, choose **one** tree. These two public overlays reproduce the original file identities against the same SSS base. Later additions to unrelated Python modules can change the attested identity.

| Use | Overlay commit | SHA-256 of the canonical Python file map |
|---|---|---|
| Historical replay and E2 bare reference | `91e2ccc69ba737120ddf231e48d9206208ccbd1e` | `dab1050f8d2eda7d90ba9a0214886fa3ed5d2e160379e516be3b9101b171d62c` |
| Controller, bridge and online checks | `a56473069a987742bfb22da21606c322e008d2ec` | `fed3d47c299833855fd1208f6e6b79e0dca48e3cc94d1933d48011f663ade5b1` |

Run this Bash fragment from a separate analysis clone with `PRIVATE` set to an existing private scratch directory. Set `OVERLAY` from the table. Use the generated tree for the model commands and the analysis checkout for the later reports. The two analysis roles share only the verified receipts.

The adapter hashes Python files under `sss` and `sss_integration`. Its
reader also imports helpers from `tools/residual`. A clean tree without
those helpers fails during import, before it can print an identity.
Take the helpers from the same pinned base for both overlays.

```bash
set -euo pipefail
umask 077
base=dc16b6e32a0336a91c8027a3880f966f7d9a8c81
tree=$(mktemp -d "${PRIVATE:?}/composition.XXXXXXXX")
sub=docs/residual/reader-transfer/paired/substeps
mapfile -t refs < <(git ls-tree -r --name-only "$base" -- "$sub" |
  grep -E '/(p4-49152[.]jsonl|compare-761[234]-packet-(direct-(36864|49152)|staged-(36864|49152|61440|73728))[.]json)$')
test "${#refs[@]}" -eq 19
helpers=(
  tools/residual/audit_structured_{calibration,delayed,locator,replication}.py
  tools/residual/reader_{address,compose,credit,ordered}.py
  tools/residual/structured_{continuation,extension,postfit,smoke}.py
)
git archive "$base" sss sss_integration "${helpers[@]}" "${refs[@]}" | tar -x -C "$tree"
git archive "${OVERLAY:?}" sss/suites/ascii_school/learned sss_integration/learned \
  docs/residual/learned-composition/{banks,parents}.json | tar -x -C "$tree"
printf '%s\n' "$tree"
```

From inside `"$tree"` in the assigned environment, check the reported
source digest and requested identity with `--inspect`. The 19 public
summary files cover 21 entries in the reader register. One field-only
file contains all three seeds. No private checkpoint is in these archives.

## Synthetic checks

From the repository root under an allocated CPU with one thread and no accelerator visibility, run the following. The test double checks handling of the requested inputs and trace outputs. Its answers are inadmissible as model results.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m unittest sss_tests.test_learned_composition sss_tests.test_composition_report
python -B -m unittest sss_integration.learned.test_replay sss_integration.learned.test_controller sss_integration.learned.test_system sss_integration.learned.test_original_records
```

## E1 and the E2 frozen reference

Use the [replay commands](PLAN.md#private-replay-interface) for a single verified immutable checkpoint at a time. Preserve the original PyTorch, device, precision and decoder. For the historical packet comparisons this means PyTorch 2.14.0+cu132. For the three field-only controls this means 2.7.1+cu118. The historical P4 field replay uses the explicit option `--fraction .12` under its own hardware grant. Keep the original work and its output paths read-only. A failed gate never counts as a wrong answer.

The private replay index is a JSON object with the replay source digest in `source` and a `runs` list. Each row contains the `id` from inspection, `checkpoint` digest, byte `size`, digest of the original `design`, and `metadata` with the SHA-256 of that run's original manifest. Persist the roster before receiving predictions. Use the separate metadata command on private manifests and their compressed step files first. It hashes the original group flags and the public count projection independently. Never infer individual group memberships from published totals. The command requires all 18 historical metadata records. Protect the new proof with an independent hash and a no-clobber private destination. The reducer recomputes the group outcomes, partitions and matching IDs. It rejects incompatible replay receipts. An absent predecessor leaves a blank interval.

```sh
set -C
python -BS -m tools.residual.learned.attest "$REPLAY_INDEX" \
  docs/residual/learned-composition/parents.json "$HISTORY_1" "$HISTORY_2" > "$NEW_PROOF"
python -BS -m tools.residual.learned.alternatives "$REPLAY_ROOT" "$NEW_E1" \
  --pins "$REPLAY_INDEX" --attestations "$NEW_PROOF"
```

For the [independent P4 check](E2-READERS/README.md), provide a private `delivery.json` keyed by the three `parent_replay` IDs in the privately attested `policy-lock-1.json` alongside the replay directory. Its public fields must match [controller.json](controller.json). Do not export its private entries. Each entry contains `private` and `complete`, the separate SHA-256 digests of `private.json` and `complete.json` under that run ID. Obtain them from the original owner and compare after copying. The reducer checks historical primitive, conflict, joined path and shifted-key counts before writing any table.

```sh
python -BS -m unittest sss_tests.test_composition_anchors
python -BS -m tools.residual.learned.anchors "$REPLAY_ROOT" "$PRIVATE/delivery.json" "$NEW_ANCHORS"
```

## E2 and E3

Check the [three initial fingerprints and twelve ordered training streams](controller.json) from the frozen policy source. Each of the four treatments draws the same 98,304 table, starting-key and row-order triples within a seed. The requests themselves differ. The curriculum controller starts from the trained balanced policy. All other policies use the published initial fingerprint. No new data is sampled at resume.

Start one private controller root per comparison series. Keep the shared reference root read-only. Every data reader checks that the original single-call census matches on common graphs before adding the second relation table. Here `IDX` is 18, 19 or 20 for 7612, 7613 or 7614. Use the existing host owner to supply the verified read-only input descriptor, assigned device and explicit grant. The grant includes the inspected identity and code, all replay floors and an evaluation time ceiling `max_evaluation_s`. Inspect first using only `--inspect` in place of all arguments from `--grant` onward.

```sh
python -B -m sss_integration.learned.bridge "$IDX" "$REPLAY_ROOT" \
  --grant "$GRANT" --metadata "$RUN_JSON_SHA" --folder "$PARENT_RECORD" \
  --root "$CENSUS_ROOT" --source-fd 3 3<"$READ_ONLY_COPY"
```

For the binary controller, omit `--expanded`. For the other arms, `CENSUS` points at the completed run under the census root. Each arm has a fresh optimizer and random stream. The curriculum fork starts from the verified final balanced controller. The one-thread CPU policy uses the frozen reader's exhaustive lookup indexed by the actual actions. Intervals end at 0, 3,072, 6,144, 9,216 and 12,288. The grant must name `through` and match the requested horizon. A complete claim is rechecked rather than repeated. A stale lease requires proof of release, matching lease receipt in both `closed_previous` and `--closed-previous`, and a new allocation.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m sss_integration.learned.train "$SEED" binary "$REPLAY_ROOT" "$POLICIES" --inspect
python -B -m sss_integration.learned.train "$SEED" "$ARM" "$REPLAY_ROOT" "$POLICIES" \
  --expanded "$CENSUS" --grant "$GRANT" --through "$STEP"
python -B -m tools.residual.learned.policies "$NEW_TRAINING_REPORT" "$VERIFIED_ARM_1" "$VERIFIED_ARM_2"
```

Pass only completed ledgers to the training reducer. Include each verified arm once. The full 4×4 scores and first-error counts are in the aggregate record for each reading. Retention means passing the same six-view group at both primary readings. Only compare concentrated and balanced within seed, with common initial weights, paired tables, key order, readings and budget.

### Separating instruction sets in saved results

Use this optional analysis on the same completed policy folders. No reader runs and no policy is updated.

```sh
python -BS -m unittest sss_tests.test_composition_instructions
python -BS -m tools.residual.learned.policies --by-instruction \
  "$NEW_ORDER_REPORT" "$VERIFIED_ARM_1" "$VERIFIED_ARM_2"
```

For each order, we regrade the saved actions on the original request, the changed starting key and the reordered rows. All three require every correct action, emitted symbol and stop. We report the intersection of passing groups at 9,216 and 12,288 updates along with gains and losses. This comparison keeps the program fixed. The six-view result also requires three requests that change the program. The required retained six-view score stays unchanged.

For example, the six-view AA test includes BA. Failure there can conceal success under the AA instruction. In the report, `panels.fresh.unchanged_instruction.AA` isolates the three AA requests. `panels.fresh.retention.AA` keeps the original six. Neither analysis reads the confirmation panel.

### Which operations did the binary controller issue?

Run this descriptive check on three fully verified E2 folders after the original reducer. Use the same folders and their `--by-instruction` report. The script requires the same model digest, checkpoint, episode order, decision digest and score totals at both readings. It does not read the blind or confirmation panels.

```sh
python3 -BS -m unittest sss_tests.test_composition_actions sss_tests.test_composition_instructions
python3 -BS -m tools.residual.learned.action_pairs \
  "$NEW_ORDER_REPORT/scores.json" "$NEW_ORDER_REPORT/actions.json" \
  "$VERIFIED_7612" "$VERIFIED_7613" "$VERIFIED_7614"
```

The original score's `first_1_operation` counts requests whose first error was the first operation. A separate `flag_1_operation` marks the **first occurrence** of that kind of mistake. Neither tells us what happened at the second call. The new check reads both decisions directly. A caller can choose an invalid table, stop after one call or fail to get a valid key. We keep incomplete calls separate. A wrong final stop still counts as an issued operation.

Read `runs → 7612-binary → 12288/fresh → views → BA` in `actions.json`. The three entries cover the original, the changed starting key and the reordered rows. Each has 576 cases. The summaries distinguish pairs requested by the controller from pairs actually executed by the reader. The second request can receive exactly the key returned by a mistaken first read. Count that as faithful transport, then grade the path against the requested instructions separately. `same_issued_pair` counts each table and starting key once when all three views use the same pair. Different pairs are labeled `varied`. The three views are dependent.

## E2–E5 online measurements

Restore one dedicated device and use the same verified copy and reader census. Use the same command with `--inspect` and without the grant, source and root options first. The private controller digests form part of the locked identity.

```sh
python -B -m sss_integration.learned.screen "$IDX" "$REPLAY_ROOT" \
  "$BUNDLE" "$SPLIT" "$ARM" "$STEP" "$LENGTH" \
  --expanded "$CENSUS" --policies "$POLICIES" \
  --grant "$GRANT" --metadata "$RUN_JSON_SHA" --folder "$PARENT_RECORD" \
  --root "$ONLINE_ROOT" --source-fd 3 3<"$READ_ONLY_COPY"
python -B -m tools.residual.learned.online "$ONLINE_ROOT" "$NEW_TRAINING_REPORT/scores.json" "$NEW_SYSTEM_REPORT"
```

| Bundle | Arm | Length | Controller step |
|---|---|---|---|
| supplied | binary, balanced | 2 | one shared control labeled 12,288 |
| learned | binary, concentrated, balanced, curriculum | 2 | 9,216 and 12,288 |
| ordinary, zero, shift, donor | balanced | 2 | 9,216 and 12,288 |
| depth-reference | balanced | 2, 3, 4, 8 | one shared control labeled 12,288 |
| depth | balanced, curriculum | 2, 3, 4, 8 | 9,216 and 12,288 |

Omit `--expanded` for binary. The registered development splits are `validation` and `fresh`. A control label does not mean that the supplied reference was trained as a policy. Run zero-shot depth before fitting the curriculum fork. The two-step depth subset has one program per feasible stratum and starting key. Do not pool it with the complete matrix. The registered lengths 2, 3, 4 and 8 have 2, 4, 5 and 5 feasible strata respectively. None of the four lengths supplies a hidden next instruction to the learner. Oracle-key results quantify propagation in a separate assisted reference.

For final confirmation, lock the joint comparison set after development, before inspecting any confirmation outcome. The separate grant field `confirmation` carries `sealed`, `no_tuning`, `candidates_frozen`, the three `seeds`, and all `locked_comparisons` configuration digests. Never use confirmation to choose a policy. The separate `--confirmation` report mode rejects incomplete panels. Keep blind material closed. Share only aggregate reports after reviewing them for private data.

## Planning online work

Use the inventory in an isolated analysis copy. It generates identities and upper bounds. It cannot allocate compute or issue a request. Without any saved policy input the command lists only supplied and assisted controls. Each verified controller adds only its own eligible comparisons.

```sh
python -B -m tools.residual.learned.inventory "$PRIVATE/pending.json" \
  --policies "$NEW_TRAINING_REPORT/scores.json"
python -B -m unittest sss_tests.test_composition_inventory
```

Each full seed and split has 38 comparisons. A call means one freely generated symbol and an independently generated stop. Maximum calls assume that every request reaches its allowed depth. A wrong first action or an early stop can reduce measured work.

| Comparison | Maximum calls, one seed and panel |
|---|---:|
| Binary, including the supplied loop, sham and shift | 221,184 |
| Two four-operation schedules with supplied loop | 276,480 |
| Explicit and latent including one-hot, zero, shift and donor checks | 497,664 |
| Depth references with generated and oracle keys | 131,328 |
| Zero-shot depth at both readings | 262,656 |
| Two-call retest of trained-depth controller | 110,592 |
| Trained-depth paths | 262,656 |
| Total | 1,762,560 |

Validation and fresh each have 114 comparisons across seeds. The unobserved confirmation panel has its own 114. Once all twelve policies and all candidate choices are fixed, the same inventory command with `--lock-confirmation` writes the complete comparison digest list to a new private file. Preserve that exact list and the input report digest for the entire assessment. No run in this step gains a grant. Use the locked list in every subsequent confirmation allocation. It is an error to generate a partial release or to tune after seeing any results.
