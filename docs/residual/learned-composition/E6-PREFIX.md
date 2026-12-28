# Matching histories before comparing reader sizes

This is a plan for new training, with synthetic checks only. The [earlier readers](parents.json) remain independent references. The [geometry and exposure comparison](E6-DESIGN.md) fixes the lessons, teacher signals and number of examples. The [pilot](E6-PILOT.md) measures cost separately. It cannot supply a starting weight.

## Which updates can be shared?

Each bar below spans 12,288 updates of eight requests. A new seed and shape begin with a fresh reader. Direct and value practice start at identical weights within that seed and shape, each with empty optimizer state. After 24,576 updates, field practice and staged composition inherit the very same verified checkpoint, including moments, cursor and random state.

| Path | 1–12,288 | 12,289–24,576 | 24,577–36,864 | 36,865–49,152 |
|---|---|---|---|---|
| Direct | Compose | Compose | Compose | Compose |
| Shared prefix | Read value | Select field | — | — |
| Field reader | From prefix | From prefix | Select field | Select field |
| Staged | From prefix | From prefix | Compose | Compose |

Keeping the first two bars of the last two paths together saves 24,576 updates. Matching minibatch identities alone cannot justify sharing any later state. BA stays out of composition practice. The direct and staged native comparisons use 36,864 and 49,152. Only the field reader at 49,152 may supply a controller. No extension is part of this comparison.

## What counts as the same continuation?

[The segment planner](../../../sss/suites/ascii_school/learned/segments.py) checks the original order digests, resolves each 3,072-update block and its predecessor and binds each child to the exact prior checkpoint and model. The 40 physical blocks per seed cover 122,880 updates and 983,040 presentations. The version, implementation, shape, device model, framework version, activation recomputation, order, training seed and bank enter the identities. An independently rerun 30M control has a separate identity. External historical controls retain their recorded execution settings.

A matching metadata record alone does not authorize work or prove a restore. The executing adapter must still check the saved bytes, immutable parent receipt, reader fingerprint, optimizer, RNG, cursor, independent allocation and live margins. A partial block has no completion status. Resume only from a verified save after accounting for prior attempts and confirming release. No instruction here authorizes access to another worker's run.

| Shape | One raw weight and Adam state, bytes | Forty raw states, bytes |
|---|---:|---:|
| 2,965,248 | 35,582,976 | 1,423,319,040 |
| 30,451,712 | 365,420,544 | 14,616,821,760 |
| 100,083,200 | 1,200,998,400 | 48,039,936,000 |

The last column assumes retention of every block ending from one seed. It excludes metadata, predictions, probes, failed attempts, extra copies and the host reserve. The estimate from a real pilot must include actual save size and memory peaks. A pilot's single practice table cannot predict full evaluation cost. Record training, scoring, transfers, checkpoints and retries separately.

## Verification

On an authorized CPU, from the matching analysis checkout, run

```sh
python3 -BS -m unittest -v sss_tests.test_composition_segments
```

The fixture checks order, parent substitution, two distinct child identities, resets, unsupported endpoints and the arithmetic of measured costs using invented timings. It opens the public parent register only. No run allocation, checkpoint read or quality result follows from this test.

## Execute a measured child

Use one isolated tree for the [pilot](E6-PILOT.md) and [reader adapter](../../../sss_integration/learned/reader_segment.py). Keep the original 30M trees and receipts separate. The CPU checks below include two synthetic minibatches on the smallest registered reader, exact Adam state, RNG and next-step equality after restoration. They create no research checkpoint.

```sh
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -B -m unittest -v sss_integration.learned.test_reader_segment
```

After an allocation owner has checked the complete 30M procedure and verified the cost pilot, inspect a single proposed unit. Use the exact PyTorch device name, the same recomputation setting as the pilot and the matching code digest.

```sh
python -B -m sss_integration.learned.reader_segment 3M 7612 value_fields 3072 \
  --device-name "$DEVICE_NAME" --inspect
```

The first block starts from scratch. The other scratch start is direct composition at 3,072. Every later block needs the immutable previous receipt and its independent hash on **both** inspection and execution. For example, the first staged block ends at 27,648 and starts from the shared field checkpoint at 24,576.

```sh
python -B -m sss_integration.learned.reader_segment 3M 7612 staged 27648 \
  --device-name "$DEVICE_NAME" --parent "$SHARED_RECEIPT" \
  --parent-pin "$SHARED_SHA" --inspect
```

For execution, replace `--inspect` with the following arguments only under a new matching allocation.

```sh
--root "$PRIVATE_ROOT" --grant "$THIS_INTERVAL" \
--pilot "$SEALED_PILOT" --pilot-pin "$PILOT_SHA"
```

The private grant includes the standard single-owner, host, volume, reserve, timing and staging fields, plus the exact code, run ID, purpose `E6-reader`, profile, `pipeline_checked=true`, `pilot_only=false`, `pilot_receipt`, `parent_receipt` (null at initialization), `max_steps=3072`, ending `step`, parameter ceiling, GPU fraction, `host_allowance_B` and `max_interval_s`. Allow for a full native evaluation and its independent replay on the registered boundaries. A pilot only times a single practice graph. A host guard and hard time limit must cover the entire process including load and store. Stop dispatch on contention or loss of allocation.

Each run directory contains an append-only lease history. Read the final release, checkpoint digest, measurement digest, complete receipt and independent SHA together. A failed attempt keeps its status. `--closed-previous` requires an owner-verified digest of the exact interrupted lease and matching authorization. A new attempt restores the previous complete block. Provisional progress contains no transferable state.

We recheck native and standalone readings at 36,864 and 49,152 for direct and staged and at 49,152 for the field reader. A boundary with recorded scores is replayed before extending it. The saved observation separates training time, probe and replay time, input rows, forward batches, save and load, host peak, allocated GPU peak and reservation. Intermediate controls and predicted symbols remain private. None of the new reader sizes has a measured outcome in this design note.

## Measure the caller separately

[The size adapter](../../../sss_integration/learned/size_control.py) accepts only a completed and released E6 field history with the verified 49,152-step practice order. Point `FIELD` at its fixed `complete.json`. Bind `FIELD_SHA` independently. The direct and staged checkpoints are native E1 controls. A rehearsal, composed reader or resized historical state cannot supply the field history.

Use the same pinned analysis tree and PyTorch build throughout this cohort. Exercise the dispatch checks on a separately assigned CPU. The fixture uses synthetic metadata and no trained weights.

```sh
CUDA_VISIBLE_DEVICES="" python -B -m unittest -v sss_integration.learned.test_size_control
```

For the commands below, use private per-size roots on the authorized volume. Inspection reads the supplied, sealed inputs to identify a unit. It cannot train, claim a job or start a screen. Under a separate matching grant, replace `--inspect` with `--grant "$GRANT"` for exactly one unit. The regular resource preflight and guard still apply. In addition to normal grant fields use the exact `purpose` (`E6-census`, `E6-controller` or `E6-screen`), `reader_receipt`, `reader_run`, `profile`, `code`, `max_parameters` and `pipeline_checked`. A GPU unit needs one matching device, `fraction` and `max_evaluation_s`. An independently assigned CPU unit needs the exact `through` reading.

1. Verify single-call controls and replay the supplied path on the same episode through the actual reader. The second table uses the ordinary two-relation interface.
2. Train each caller with only practice traces and its own optimizer. Use fresh initializations at zero for binary, concentrated and balanced, each followed by 3,072, 6,144, 9,216 and 12,288. The four actions, returned status, recurrent cell and training budget are identical across reader sizes. A changed seed, frozen reader or data tape changes the run identity.
3. Compare both primary saves on the original registered validation and fresh development tables. Use the existing `supplied`, `learned`, `ordinary`, `zero`, `shift`, `donor`, `depth-reference` and `depth` cases under the same arm restrictions. Retain each unsuccessful prediction. The caller never sees table contents. An emitted key, a probability mixture and an oracle intervention have separate identities.
4. Permit a separate curriculum fork only after a complete review of the zero-shot depth comparisons, identified by `depth_review` and `zero_shot_complete` on its grant. Use the matching balanced final checkpoint and a fresh controller optimizer. Keep all eight-hop programs out of training. Confirmation remains sealed in this adapter.

```sh
python -B -m sss_integration.learned.size_control census "$FIELD" "$FIELD_SHA" \
  --censuses "$CENSUSES" --inspect
CUDA_VISIBLE_DEVICES="" python -B -m sss_integration.learned.size_control \
  controller "$FIELD" "$FIELD_SHA" --arm balanced --step 0 \
  --censuses "$CENSUSES" --policies "$POLICIES" --inspect
python -B -m sss_integration.learned.size_control screen "$FIELD" "$FIELD_SHA" \
  --arm balanced --step 9216 --length 2 --bundle learned --split fresh \
  --censuses "$CENSUSES" --policies "$POLICIES" --screens "$SCREENS" --inspect
```

Keep the supplied controls, raw observations and every identity private. Analyze within one size at a time with the policy reducer and the online panel loader using the exact field descriptor. Compare sizes only after checking the same tasks, instructions, horizon, order, paired seeds and primitive read eligibility. Do not combine a historical control and a new matched reader as two replications of one seed.
