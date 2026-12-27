# Measuring the cost of a new reader size

The [size design](E6-DESIGN.md) gives the exact shapes and exposure budgets. This disposable pilot estimates cost on a specified allocation. It produces **zero quality observations**. Neither a pilot save nor a historical weight resized to a new width can enter the size comparison.

## Before an allocation

Use the isolated SSS revision containing the [pilot](../../../sss_integration/learned/size_pilot.py). The historical replay and policy trees in the [reproduction guide](REPRODUCE.md) have different source identities. Keep them intact. On an assigned CPU with a private temporary directory, check the constructor, original size guard, practice order and resource rejection paths.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m unittest -v sss_integration.learned.test_size_pilot
python -B -m sss_integration.learned.size_pilot 3M 7612 --inspect
```

Inspection prints the run identity and source digest. Use the same interpreter build for inspection and execution. Specify one of `3M`, `30M` and `100M` and seed 7612, 7613 or 7614. Use `--recompute` on both commands if the planned history includes activation checkpointing in blocks 1, 2, 3 and 5. Changing that flag creates a new identity.

## What is timed?

The pilot initializes a packet reader from scratch and checks an uninterrupted update against restoring a split save. It then starts again at the same initial fingerprint with an empty optimizer. Three segments exercise value requests, field selection and two-operation composition in that order. Each segment takes two warm-up updates and eight measured updates with eight requests each. Each uses the beginning of its own stream in the registered staged practice order. BA stays excluded from composition lessons.

| Measurement | Scope |
|---|---|
| 30 updates | Three segments including warm-up, 240 practice presentations |
| 24 timed updates | Synchronous time per full optimizer step including minibatch transfer |
| 3 split-probe updates | Separate restart check before the timed reader is initialized |
| Practice probe | One practice table pair, used only to verify identical inference after restore |
| Save and recovery | Save, readback, SHA-256, weights, AdamW, cursor, RNG and repeated probe |
| Peak allocation | From process start through training and through the full pilot, reported separately |
| Peak reservation and host RSS | Process peaks measured separately from allocation |

The grant must come from the allocation owner after the 30M pipeline and controls have been exercised. It must protect existing reservations, save windows, shared I/O and host margins throughout. Both the permitted fraction of total device memory and available space above the GPU reserve must exceed the weight, gradient and moment payload. This necessary check cannot predict activation or temporary storage. The old 12% allocation on an 8 GB device would provide at most 960 MB on a decimal basis, below the large reader's 1,601,331,200-byte payload. Do not increase an existing allocation in place.

Use an existing private root on the granted volume with spare staging space beyond its reserve. Supply the owner's normal SSS grant fields plus the exact `code`, `purpose=E6-cost`, `profile`, `max_parameters`, `pilot_only=true`, `pipeline_checked=true`, `fraction` and finite positive `max_pilot_s`. The caller must already have a single allocated accelerator visible, a host pressure guard and a hard time limit. Use a separate shell from CPU inspection.

```sh
python -B -m sss_integration.learned.size_pilot 3M 7612 \
  --root "$NEW_PILOT_ROOT" --grant "$PILOT_GRANT"
```

The private receipt reports per-task sample times, the measured save size and two training-only projections. The independent estimate counts 147,456 updates per seed. The conditional shared-prefix estimate counts 122,880, valid only after a verified identical prefix with matching moments, RNG and cursor. Add evaluation, transfer, save, restart and queue costs separately. A short run cannot establish long-run stability. No grant to start a full reader history follows from a successful pilot.
