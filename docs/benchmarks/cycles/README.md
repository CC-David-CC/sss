# Does alternating the step size help?

[Completed observations](summary.csv) · [Fixed rates](../rates/summary.csv) · [Round metrics](../matrix/rounds.csv)

The 30.48M model resumes from the same round 256 parent within each seed. All arms use 2,048 examples, 64 full-weight AdamW steps per round, and the same lesson order. The fixed reference uses 0.00006875. The two alternating rates are 0.000055 and 0.0000825, at 80% and 120% of the reference. Every complete 16-round observation has the same sum of scheduled learning rates across 1,024 steps. Adaptive moment estimates, clipping and gradients can still change the realized update sizes.

| Mode | Examples in consecutive steps | First rate | Second rate |
| --- | --- | --- | --- |
| eighth | 32 then 32 | Fixed | Fixed |
| step-low-first | 32 then 32 | Low | High |
| step-high-first | 32 then 32 | High | Low |
| big-high | 48 then 16 | High | Low |
| big-low | 48 then 16 | Low | High |
| big-fixed | 48 then 16 | Fixed | Fixed |

Two further arms, round-low-first and round-high-first, alternate rates every 64 steps, keeping the batch fixed at 32. Compare both phase orders. Changing which phase ends the run can shift endpoint scores.

In the unequal-batch arms, the training objective is averaged over supervised tokens within each step. The 48 examples are split into memory-bounded microbatches before a single update. The larger step has a larger sample when using big-high. The reverse pairing and big-fixed are essential controls because changing batch boundaries changes the relative weight of individual examples. All comparisons use the same probes within each seed and round.

The summary lists only completed 16-round windows. Final is the exact count of 675 at round 272. Always counts items correct on all 16 rounds. Exact, fresh, familiar, lost, retained, gained and loss columns are round means. Fresh and familiar each have 168 items per round. Deltas compare to the fixed reference. Avoid ranking by a single seed or inferring a local minimum from a flat score.

## Reproduce

Use the original dense run directory, its round 256 checkpoint and SHA-256 sidecar. Set SOURCE, PARENT, BANK, UPDATES and SEED separately for each run. Use a new destination for each seed and mode. To resume, keep that directory and omit the fork command. The first restart tests recovery after one round.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
for mode in constant eighth step-low-first step-high-first round-low-first round-high-first big-high big-low big-fixed
do
  target="$UPDATES/$mode/$SEED"
  python3 -m sss_integration.ascii_fork "$SOURCE" "$PARENT" "$target" "$mode"
  for look in 257 272
  do
    python3 -m sss_integration.ascii_research "$BANK" "$target" --seed "$SEED" --until "$look" --update-study "$mode"
  done
done
python3 -m sss.suites.ascii_school.cycle "$UPDATES" "$BANK" summary.csv --partial
```

Omit the partial flag to require every mode for seeds 4201, 4202 and 4203. The reporter also verifies the per-update example counts, aggregate supervised-token counts and actual optimizer rates logged by unequal-batch runs.
