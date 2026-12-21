# Cost of switching precision over 128 updates

At 0.000034375, both treatments took 117 seconds in total on monitor-middle. Staying at Q1 preserved 46 more fresh answers in aggregate at the endpoint than switching directly to Q4. Each comparison uses the same Q1 round-256 parent within seed, Q4 gradient sums, BF16 moments and 128 full-weight updates across two rounds.

| Seed | Fresh Q1 /168 | Fresh Q4 /168 | Frozen Q1 /675 | Frozen Q4 /675 | Q1 seconds | Q4 seconds |
|---|---:|---:|---:|---:|---:|---:|
| 4201 | 82 | 67 | 346 | 283 | 40 | 39 |
| 4202 | 80 | 65 | 304 | 256 | 38 | 40 |
| 4203 | 80 | 64 | 336 | 274 | 39 | 38 |
| Total | 242 | 196 | 986 | 813 | 117 | 117 |

Q4 conversion scored 963 frozen hits across seeds, falling to 946 after one update. By update 128 the model had lost 278 previously correct answers from the replayed parent, against 41 for Q1. New successes partially offset these losses.

[Per-seed rates and archive digests](116.csv) use the mean fresh score in rounds 241–256 as baseline. Subtract it from the single fresh score at 258 and divide by elapsed seconds including startup, evaluation and saves. The equal-seed mean is −0.0055 answers/s for Q1 and −0.4003 for Q4. This noisy diagnostic measures immediate disruption. The [48-round study](../transfer-304/README.md) uses a longer averaging window and a different rate. Neither estimates a ceiling.

## Reproduction

Use SSS commit 636acf6442bd9c3aca49bf23d05482fce646694c for training. On independently allocated hardware with CUBLAS_WORKSPACE_CONFIG=:4096:8, run each seed 4201–4203 once per arm stay and jump. Set DEADLINE to the allocation end in Unix seconds. Use isolated output directories and record START and DONE lines with the seed-arm key and Unix time around each command.

```sh
python -m sss_integration.ascii_precision_path "$BANK" "$ROOT/q1-sum4-$SEED-256-v1" "$OUT/$SEED-$ARM" --seed "$SEED" --arm "$ARM" --transfer --sums Q4 --rate sixteenth --until 258 --reserved-until "$DEADLINE"
```

Copy each completed directory independently into a new sealed directory under its seed-arm key. Verify file hashes against the original before and after copying. Include timing.log in the sealed directory. Using the accompanying audit code, run `python -m tools.residual.short_transfer "$ROOT" "$SEALED" sixteenth new.csv`. Only aggregate measurements and digests are public. The original quarter-rate code hash differs, so matched quarter-rate controls are pending.
