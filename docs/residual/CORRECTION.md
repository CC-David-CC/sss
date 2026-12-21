# How much correction memory should Q4 training keep?

[Measured results and hashes](fixture-v1/correction.json) · [Prespecified design](fixture-v1/r4-plan.json) · [Codec](CODEC.md) · [Runner](../../sss_integration/ascii_carry_study.py) · [Verifier](../../tools/residual/carry_receipt.py)

**The smallest buffers cut turnover, while direct Q4 learned more new answers in this one round.** The difference between preserving a numerical update and improving an answer is measurable. Exact FP32 correction eliminated the discarded error at the first sampled update. It added no net fresh answers over direct Q4 at the end of the round. The two methods differed on two fresh answers.

One 30,482,944-parameter parent, seed 4201, round 256. The six arms saw identical tasks, token masks, initial Q4 weights, inherited AdamW state, update boundaries, rounding stream and evaluation IDs. Each arm made 64 updates on 2,048 examples, with 342,038 training tokens and 42,997 supervised labels. Every matrix used direct Q4 with 32 weights per group. Vectors stayed dense. This is the round-257 calibration on an RTX 3070 with PyTorch 2.7.1+cu118 and desktop graphics. No model qualified for promotion.

## Conversion before learning

The Blackwell archive and RTX replay each scored 429/675, with one answer gained and one lost across backends. This excludes the pilot from strict historical comparisons. Converting the **local** parent to Q4 lost seven frozen answers and gained four, leaving 426/675. Familiar answers went from 120 to 123. Fresh stayed at 103 with one gained and one lost. Initial correction was zero. The parent and converted model were measured again on every arm.

## After one round

| Persistent correction | Fresh /168 | Fresh gained / lost from conversion | Frozen /675 | Frozen gained / lost from local parent | Familiar /168 |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 108 | 10 / 5 | 441 | 42 / 30 | 125 |
| FP32 | 108 | 9 / 4 | 439 | 43 / 33 | 127 |
| FP16 | 108 | 9 / 4 | 442 | 44 / 31 | 126 |
| Q8 | 108 | 9 / 4 | 440 | 40 / 29 | 126 |
| Q4 | 105 | 5 / 3 | 432 | 18 / 15 | 126 |
| Q2 | 105 | 4 / 2 | 431 | 17 / 15 | 127 |

102 fresh answers were correct across every arm, 111 in at least one. A favorable retention count can accompany less acquisition. Only later rounds can tell us whether the lower turnover persists.

| Correction | Extra bytes including scales | Discarded error norm | Measured training peak, bytes | Training tokens/s | Round seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0 | 2.82269 | 1,204,778,496 | 33,991 | 12.12 |
| FP32 | 121,896,960 | 0 | 1,326,675,456 | 14,242 | 26.47 |
| FP16 | 60,948,480 | 0.00059 | 1,265,726,976 | 13,418 | 27.79 |
| Q8 | 34,283,520 | 0.02743 | 1,239,062,016 | 9,223 | 39.14 |
| Q4 | 19,046,400 | 0.03562 | 1,223,824,896 | 8,165 | 44.20 |
| Q2 | 11,427,840 | 0.09282 | 1,216,206,336 | 6,455 | 55.38 |

The L2 norm spans 33 matrices at the first committed update only, with arithmetic roundoff counted separately. Each arm started with the same proposed update and the same realized movement. FP32 moments alone occupy 243,863,552 bytes. Packed weights and scales require 19,046,400 bytes, plus 34,944 dense and buffer bytes. During training we also hold decoded matrices and gradients. The measured peak is the maximum PyTorch allocation and excludes desktop memory. The JSON includes the evaluation peak, reserved peak, host RSS high-water mark, state components, checkpoint size, sampled thresholds and observer dispatch time. Activation-only storage and energy remain unknown. The observer dispatch measurement excludes asynchronous device completion.

Timing includes the measured round, evaluation, decoding, saving and rehashing the checkpoint. Setup and conversion are separate. The packed reference codec performs many small operations and validity checks on every update. A smaller representation was slower here. A profiler and a matched optimized implementation are needed to assign that cost to individual operations. Execution order was direct, FP32, FP16, Q8, Q4, Q2. Only one timing per arm is available.

## Decision and next budget

The three-seed, 16-round study remains unsubmitted. First replicate on the parent backend with matching prior answer IDs. Estimate 9,845 seconds (2 h 44 min) for 288 rounds at these RTX measurements, before initialization, queueing or retries. Two checkpoint slots per run project to 10,962,562,962 bytes before parents, trace records and temporary copies. The reference machine and production backend differ. Reserve each device independently. No equivalence margin has been chosen. Keep all six arms, compare mean fresh accuracy over matched windows and inspect any apparent retention benefit alongside acquisition. Do not choose a winning codec from this pilot.

## Reproduction

Use the source revision recorded in the JSON for measurements. Follow [the isolation rules](ISOLATION.md). Supply a private read-only history with the original source.sha256, baseline and rounds 1 and 256, plus the separate sealed parent.pt and parent.sha256. The history directory is a fixed snapshot. Each run uses an empty destination. Set the current reservation expiry in UTC epoch seconds and allow only the assigned BF16-capable device. This loop is for an independently granted allocation. Verify D and F before the remaining arms. The command records research measurements only.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
for arm in D F H P8 P4 P2
do
  python -m sss_integration.ascii_carry_study "$BANK" "$PARENT" "$HISTORY" \
    "$OUT/carry-a1-$arm" --seed 4201 --arm "$arm" --until 257 \
    --revision "$GIT_REVISION" --reserved-until "$END_EPOCH" || exit 1
done
```

Use the review branch's reporter after all six heads verify. The reporter reads only committed arms. It checks observation hashes, Q4 contents, payload sizes, input and panel matching, rounding and the first update before emitting aggregates.

```sh
python -m tools.residual.carry_receipt "$OUT" "$REPORT/correction.json"
```

## Restart check on the GPU

For seed 4201, a separate FP32 feedback run continued from the verified round-257 state. An independent run went directly from the same round-256 parent to 258. Both reached 458/675 frozen and 103/168 fresh. The decoded weights, packed Q4 state including feedback, optimizer, CPU and GPU random states, cursor and both rounds of numerical measurements matched exactly. The two files have different hashes because elapsed times and their dependent record hashes differ. See the [comparison receipt](fixture-v1/restart-f.json) and [verification code](../../tools/residual/carry_restart.py). This checks one restart on one device. Round 258 has no matched six-arm comparison.

To repeat the check, use the same reservation safeguards and revision as above. Start with a separate, verified, writable copy of the completed F run in `carry-split-F`. Keep the original read-only. Start `carry-continuous-F` in an empty destination. The reporter requires two complete histories and excludes variable timing and memory measurements from the comparison.

```sh
for run in carry-split-F carry-continuous-F
do
  python -m sss_integration.ascii_carry_study "$BANK" "$PARENT" "$HISTORY" \
    "$OUT/$run" --seed 4201 --arm F --until 258 \
    --revision "$GIT_REVISION" --reserved-until "$END_EPOCH" || exit 1
done
python -m tools.residual.carry_restart "$OUT" "$REPORT/restart-f.json"
```
