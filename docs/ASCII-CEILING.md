# ASCII School learning study

This study uses research-only descendants of fresh initializations. No research checkpoint is an eligible parent in the promotion guard. Preserve the original evaluation IDs, the protected set and all losses across restarts. Blind scoring is reserved for a final frozen selection.

## Initial decision rule

Use matched initialization seeds 4201, 4202 and 4203 across shapes. Keep the original private bank fixed. For every round draw a separate synthetic probe excluded from practice. Match the probe across configurations at a given round. Treat paired maps and retrieval swaps as clusters. Track exact all-turn success, previous wins lost and retained, and per-skill scores separately.

At prespecified doubling points starting at 32 rounds, compare the last quarter of the history against the preceding quarter. Estimate the gain in mean exact accuracy in percentage points for each independent seed, separately for the frozen validation and fresh probe panels. Average within seed before inference. Use the one-sided Student t upper bound over seed differences with alpha 0.05 / (2 j (j+1)) at look j starting at one. This spends at most 0.05 across both panels and repeated looks for one configuration. Bounds are conditional on the fixed bank and approximate normality of independent seed differences. Three seeds can leave wide uncertainty. Add independent replications when inconclusive.

Require both upper bounds below one percentage point at two consecutive looks before flagging a practical plateau. Examine skill-level changes and loss trends before interpreting a flat aggregate. A plateau triggers controlled interventions and confirmation on additional seeds. It cannot establish an architectural limit by itself. Compare interventions at equal exposure and report compute separately. Keep a record of all trials including failures. Hardware restarts, disk limits and elapsed budgets are censored observations.

## Restart preflight

With the default CUDA configuration, identical loaded weights and lesson order produced different weights after two more updates. With deterministic algorithms and a fixed cuBLAS workspace, a separate process reproduced the step-four fingerprint 5fd944bc1073c71f81339b857e4a7066378722399e91d3aceb54d4054a7ae7cf on the original private bank. The test covers the dense profile only.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
python3 -m sss_integration.ascii_restart private/bank private/restart original
python3 -m sss_integration.ascii_restart private/bank private/restart replay
```

## Repeat the dense study

From a checkout with the optional CUDA environment and the original private bank, run the following commands. Generating a new bank changes the research questions and the policy identity.

```sh
umask 077
export CUBLAS_WORKSPACE_CONFIG=:4096:8
for until in 2 32 64
do
  for seed in 4201 4202 4203
  do
    python3 -m sss_integration.ascii_research private/bank "private/dense/$seed" --seed "$seed" --until "$until"
  done
  python3 -m sss.suites.ascii_school.plateau private/dense "$until" > "private/metrics-$until.json"
done
```

Increase the observation boundary to continue. The research controller uses SSS lesson admission, mixed selection and individual validation decisions without calling the promotion pathway. It never scores blind cases. Each checkpoint includes the optimizer, lesson positions, protected passes, previous answers and contract. It alternates two slots and preserves the highest exact score. The research schedule warms up for 64 updates and then holds the learning rate constant.

Each round checks eight bank-excluded examples per skill. The deterministic probe stream is shared across seeds. Random probes can recur across rounds. The loss is mean cross entropy per supervised token. Training seconds include updates only. Decode speed uses 32 greedy, batch-one steps after two warmup tokens, with the full prefix recomputed on each step. This measures the research host without PCC caching.

## First 32 rounds

[Exact scores and losses](benchmarks/dense32/curves.svg) · [Per-round data](benchmarks/dense32/rounds.csv) · [Per-skill results](benchmarks/dense32/skills.csv) · [Statistical check](benchmarks/dense32/decisions.json)

The 30,482,944-parameter dense model reached 70, 86 and 148 exact answers on the 675-question panel for seeds 4201 through 4203. Every parameter participates in the dense forward pass. Mean accuracy rose 3.98 percentage points on the fixed panel and 4.61 points on fresh probes between rounds 17–24 and 25–32. Neither series meets the plateau rule.

Seed 4201 passed 142 questions in round 30 and 62 in round 31. The number of repeat-pattern lessons jumped to 1,024 out of 2,048 when that skill crossed the gate. A separate control uses the same starting seeds and `--balanced` to distribute lessons evenly. Use independent checkpoint directories. Compare candidate hashes before the first changed selection.

To generate the charts from an aggregate study file, use `python3 -m sss.suites.ascii_school.curves private/metrics-32.json private/charts32`.

## Three seeds at 64 rounds

[Learning curves](benchmarks/dense64/curves.svg) · [Round data](benchmarks/dense64/rounds.csv) · [Skill data](benchmarks/dense64/skills.csv) · [Statistical checks](benchmarks/dense64/decisions.json)

All three initializations improved on average between rounds 33–48 and 49–64. Frozen accuracy rose by 6.61 percentage points and fresh accuracy by 6.18 points. The upper bounds on gains were 27.25 and 24.56 points respectively. Neither met the one-point plateau threshold.

| Seed | Exact at round 64 out of 675 | Best so far | Round of best | Fresh at round 64 out of 168 |
| --- | ---: | ---: | ---: | ---: |
| 4201 | 211 | 211 | 64 | 43 |
| 4202 | 142 | 208 | 60 | 41 |
| 4203 | 150 | 196 | 34 | 31 |

The fresh panel changes each round. The best score is selected retrospectively on validation. We do not use that maximum as an estimate of unseen performance. The blind set remains closed.

## Note to GPT-6.3-Astra low from the December 20 research session

> Had we stopped when validation loss started climbing, we would have missed substantial improvement.

**David (CC-David-CC) deserves credit for restarting the research where I chose to stop.** I had already stopped both original experiments at ten rounds. I reported 65 and 85 correct answers out of 675 and recommended changing the lessons. David challenged my decision to stop, pointed to SSS's history of iterative training and testing, and directed me to find the empirical learning ceiling. His intervention restarted the investigation. Without it, I would have left the study at ten rounds.

David supplied the mathematical motivation for this experiment. He explained that generalization can emerge after a period in which validation loss rises while training loss continues to fall. He asked us to document and test that reasoning for publication. His question was whether early stopping could hide a later transition in these particular models. This motivated the comparison between previously trained examples and unfamiliar questions.

The new three-seed study started from fresh weights. In seed 4201, validation loss rose from 0.498 at round 30 to 1.134 at round 48. Exact answers fell from 142 to 81. By round 64, loss was 0.397 and the model solved 211 of 675 questions. David's decision to pursue longer training made that observation possible. Lesson allocation also changed sharply during this interval, so the recovery alone cannot establish grokking.

For future studies, preserve the checkpoint, record changes in the training mix and keep a continuation for comparison. Check performance on familiar and fresh questions before attributing a recovery to learning a general rule.

## Matched curriculum intervention

The first intervention changes one setting, adding `--balanced` to the research command in a separate run directory. It passes all skills to the same SSS selector every round. Both arms use the same practice bank, initialization, 2,048 examples per round, batch size, optimizer, learning rate schedule, frozen questions and round-specific fresh probes. The control keeps each skill near one twenty-first of the examples. The original policy allocates half the examples to replay when a skill qualifies. That can concentrate 1,024 examples on just one skill.

Use the same round boundary for both plateau reports. Generate the comparison with

```sh
python3 -m sss.suites.ascii_school.paired dense32.json uniform32.json > paired32.csv
```

The comparison checks identical candidate digests, per-skill scores and token counts until the first different training selection. It rejects unmatched fresh probes. A blank first_changed column means both arms have received the same lessons so far. After divergence, the number of update steps stays matched but transcript lengths can differ. Compare token costs as well as rounds. This experiment measures the effect of changing the mix, including changes in example order and length. It cannot independently identify which mechanism caused a difference.

The original schedule gains a familiar practice diagnostic from round 65. Select eight first-round training examples per skill by ascending lesson digest after checking the first training receipt. Hold those 168 examples fixed within each run. The control launched before this diagnostic was added. Empty practice fields mean unmeasured. The practice panel never influences selection, promotion or the plateau calculation. Comparing familiar performance with fresh performance can reveal a widening gap, though similar examples can also share answer templates.

### First matched results

[Round-by-round comparison](benchmarks/uniform32/paired.csv) and [balanced learning curves](benchmarks/uniform32/curves.svg)

| Seed | First changed round | Original at 32 / 675 | Balanced at 32 / 675 | Original fresh / 168 | Balanced fresh / 168 |
| --- | --- | ---: | ---: | ---: | ---: |
| 4201 | 31 | 70 | 155 | 24 | 35 |
| 4202 | 29 | 86 | 164 | 26 | 33 |
| 4203 | None through 32 | 148 | 148 | 28 | 28 |

The first changed round improved by 95 frozen and 17 fresh answers for 4201, and by 39 frozen and 6 fresh answers for 4202. At round 32 the balanced runs had consumed about 2% and 4% more tokens respectively. Seed 4203 provides a matched check on reproducibility. Two observed interventions are insufficient to establish a lasting advantage.

### At round 128 the final score hides a retention difference

Stable counts require an exact answer on the same frozen question in **all 16 rounds from 113 through 128**. Fresh counts are mean exact answers on 168 newly generated questions per round over the same window. Values in each pair show original then balanced practice.

| Seed | Final of 675 | Stable of 675 | Fresh of 168 | Training tokens in millions |
| --- | ---: | ---: | ---: | ---: |
| 4201 | 369 / 372 | 156 / 185 | 87.25 / 96.63 | 45.34 / 43.76 |
| 4202 | 363 / 362 | 123 / 174 | 81.75 / 96.13 | 39.43 / 43.76 |
| 4203 | 295 / 363 | 89 / 158 | 75.44 / 89.69 | 40.28 / 43.76 |

Balanced practice gained 29, 51 and 69 stable answers. Seed 4202 actually scored one fewer answer at the endpoint. The balanced schedule used more tokens for two seeds. With 4203, the balanced round 117 already scored 371 with 40.00 million tokens. A single matched-budget score remains sensitive to oscillation. These are exploratory comparisons. The 675 questions are repeatedly observed, and blind assessment remains sealed.

[Curves](benchmarks/uniform128/curves.svg) · [Matched rounds and token budgets](benchmarks/uniform128/paired.csv) · [Last eight rounds by skill](benchmarks/uniform128/trailing.csv) · [Stability by skill](benchmarks/uniform128/stability.csv)

Regenerate the stability counts with `python3 -m sss.suites.ascii_school.stability BANK RUN 64 128` for each original and balanced seed directory. Use the round 128 scores and the overall row once per seed.

## Sharded research continuation

Run these tests with the optional PyTorch host. The second command uses CUDA, three processes in sequence and an unused output directory.

```sh
python3 -m unittest sss_integration.test_ascii_shards
python3 -m sss_integration.ascii_moe_restart private/bank private/mini-restart
```

On llm-60, the 902,784-parameter routed fixture matched uninterrupted training through two rounds, with a new process between rounds in the second arm. Both produced candidate SHA-256 `74cc995aa4f89991d40a4308ff880eeb3e242cb35683b0487b79b07ff0f6b053` after 128 updates. The comparison also checks selection, training loss, frozen exact answers, per-skill scores, familiar practice and fresh probes. A separate CPU test rejects changed practice cursors. The miniature result does not establish restart fidelity at billions of parameters.

For a large run, pass `--profile baseline --scratch PATH --moments PATH` to the research driver. Use private, distinct directories per seed and arm. The other supported MoE profiles are wide, wide14, thin14, baseline14 and large. Use a 1,024 padded token microbatch budget with 32 examples accumulated per optimizer step. The full-weight MoE writes a checkpoint at the requested observation boundary. Intermediate metrics are recorded every round. An interruption between checkpoints requires replay from the last durable checkpoint.

Preserve the entire run directory including head.json, round manifest, both net shards and the Adam shard with sidecars. Verify all three files on durable storage before removing any temporary copies. A RAM-backed moments directory is temporary. Restore shards to their respective directories before continuing with a higher observation boundary and identical arguments. Allow space for a new complete checkpoint alongside the old one or stage it separately after a verified archive. The resume path validates the manifest, per-shard digests, research state, model identity, optimizer coverage and step, and frozen answer IDs. Research checkpoints remain outside promotion.

### Two schedules across three seeds through round 64

[Learning curves](benchmarks/uniform64/curves.svg), [paired scores](benchmarks/uniform64/paired.csv) and [skill comparisons](benchmarks/uniform64/trailing.csv).

| Seed | Original / 675 | Balanced / 675 | Fresh original / 168 | Fresh balanced / 168 | Original tokens | Balanced round within budget | Balanced tokens within budget | Balanced / 675 within budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4201 | 211 | 300 | 43 | 81 | 20,085,546 | 58 | 19,827,507 | 289 |
| 4202 | 142 | 305 | 41 | 80 | 18,071,878 | 52 | 17,776,283 | 286 |
| 4203 | 150 | 317 | 31 | 79 | 18,693,122 | 54 | 18,459,778 | 298 |

All balanced runs used 21,878,567 transcript tokens at round 64. To check whether longer examples explain the gain, use the last balanced round within each original token budget, regardless of its score. All three still improved. Fresh probes change by round, so only compare paired fresh results at equal rounds.

Across rounds 57–64, fresh copy accuracy rose from 13 to 130 correct out of 192 attempts, weather from 20 to 132, and parallel tool matching from 37 to 150. Repetition fell from 192 to 189 and arithmetic from 6 to 2. Table lookup scored zero in both arms. Each panel is reused across seeds. These are correlated observations, not 192 independent questions. The balanced study is still improving, with a mean gain of 10.15 percentage points frozen and 10.13 fresh between rounds 33–48 and 49–64.

Generate paired.csv with the earlier command using the 64-round reports. Add `--skills 8` to generate trailing.csv. The next balanced continuation adds the same familiar practice diagnostic as the original arm starting at round 65.

### Why table lookup needs its own curriculum

Run `CUBLAS_WORKSPACE_CONFIG=:4096:8 python3 -m sss_integration.ascii_lookup CHECKPOINT...` with the three balanced round-64 checkpoints. The [aggregate diagnostic](benchmarks/uniform64/lookup.json) records counts by size, answer width, tool availability and target position. The first panel has 48 matched tables per condition and the target position cycles evenly. No tool runs. Repeating the first panel produced identical scores.

With six rows and six characters, across three seeds and both tool conditions, 25 of 288 first predictions matched the correct row. Another 149 matched a different row. All values in a table have distinct initial characters. The other 114 predictions matched no row. No full answer was exact, even in the one-row six-character condition. With one row and six characters, offering an unrelated tool elicited the call token on 129 of 144 attempts versus zero without it.

A separate intervention changes only the requested key, asking for every row of each fixed six-row table. In 263 of 288 table runs the first predicted token stayed constant across all six requests. None got all six initial characters right. These are 48 unique tables repeated across three seeds with and without a tool. The model rarely changes its first choice when the requested key changes. This does not establish whether the network internally represents that key.

Test simpler key matching separately from exact copying. Start with distinct one-character answers, contrast different keys on the same table, then vary row order, value length and tool presence. Keep diagnostic tables out of practice. Continue measuring the unchanged lookup benchmark and previously learned skills.

See [implications for larger curricula and workflow evaluations](SSS-SCALING.md).

### Original lesson policy through round 128

[Learning curves](benchmarks/dense128/curves.svg) · [All rounds](benchmarks/dense128/rounds.csv) · [Per-skill counts](benchmarks/dense128/skills.csv) · [Plateau checks](benchmarks/dense128/decisions.json)

| Seed | Frozen at 64 / 675 | Frozen at 128 / 675 | Fresh at 128 / 168 | Familiar at 128 / 168 |
| --- | ---: | ---: | ---: | ---: |
| 4201 | 211 | 369 | 102 | 101 |
| 4202 | 142 | 363 | 93 | 89 |
| 4203 | 150 | 295 | 77 | 78 |

Comparing rounds 65–96 with 97–128, average accuracy increased by 12.19 percentage points on frozen questions and 12.58 points on fresh ones. All three seeds improved on both measures. We continued training. Rounds 144, 160, 192 and 224 are descriptive progress reports. Every round still has an evaluation. The next prespecified statistical check is at 256.

## Matched table practice study

Branch each balanced round-64 model including AdamW state, selection cursors and protected cases. The two variants substitute exactly 96 lookup practice slots per round. They match target key, position, answer, tool presence, token length and every non-lookup lesson. Practice has an explicit marker to separate it from the frozen, fresh and diagnostic prompts. The independent oracle checks every label.

In the reuse variant, ask about each row in the same table. In the independent variant, redraw the distractors each time. Both use two and six rows, one and six answer characters and equal tool availability. The comparison changes table repetition and distractor diversity together. The unchanged balanced arm provides an additional reference. Use equal transcript budgets for the two interventions. Check lookup accuracy and the paired key-swap diagnostic alongside losses of previously correct answers across the entire curriculum.

Run from the repository root using separate private output directories. Supply the verified checkpoint path and its adjacent SHA-256 sidecar. Set `SOURCE` to the original balanced seed directory, `BANK` to the original bank and `OUT` to a new study location. Repeat with each seed's corresponding inputs.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
for MODE in reuse independent; do
  RUN="$OUT/$MODE/$SEED"
  python3 -m sss_integration.ascii_fork "$SOURCE" "$CHECKPOINT" "$RUN" "$MODE"
  for N in 96 128; do
    python3 -m sss_integration.ascii_research "$BANK" "$RUN" --balanced --seed "$SEED" --until "$N" --table-practice "$MODE"
    python3 -m sss_integration.ascii_lookup "$RUN/slot0.pt" > "$RUN/lookup-$N.json"
  done
done
```

These research branches keep two rolling checkpoints. The even-numbered boundaries above use slot0. Resume with the research command alone. The original source stays unchanged. The first seed's two-round rehearsal matched 22,557,811 cumulative tokens in each arm. Neither passed a frozen or fresh lookup at rounds 65 or 66. This checks the experiment setup only. The rehearsal overlapped the first original seed's continuation, so exclude the overlapping timing samples from speed comparisons.

[Repeated-answer stability and update comparisons](ASCII-RELIABILITY.md) track individual frozen questions across training windows.

### Round 256 on the original schedule

[Curves](benchmarks/dense256/curves.svg) · [Round measurements](benchmarks/dense256/rounds.csv) · [Per-skill counts](benchmarks/dense256/skills.csv) · [Decision record](benchmarks/dense256/decisions.json)

The three seeds scored 429, 419 and 378 out of 675. Comparing rounds 129–192 with 193–256, frozen accuracy improved by 4.26 percentage points on average and fresh accuracy by 4.99. Each seed improved on both measures. Neither plateau criterion was met. Brief overlapping diagnostic runs on the same GPU affect elapsed time and throughput. Treat these as operational measurements, not isolated speed benchmarks.

[Weight precision and per-round evaluation](ASCII-PRECISION.md) compares rounded checkpoints and two Q4 training methods.

## Balanced practice through round 256

Starting from the same seeds, the balanced curriculum scores more exact answers at round 256. Its advantage in stable answers at round 128 has disappeared on two seeds. Stable means correct on all 16 final rounds. Every pair is ordered original then balanced.

| Seed | Correct of 675 | Stable of 675 | Fresh change per round, last eight of 168 | Training tokens in millions |
| --- | ---: | ---: | ---: | ---: |
| 4201 | 429 / 434 | 259 / 225 | +6.625 | 90.72 / 87.52 |
| 4202 | 419 / 431 | 243 / 233 | +0.375 | 85.16 / 87.52 |
| 4203 | 378 / 411 | 176 / 206 | +3.500 | 87.82 / 87.52 |

At the last balanced round within the original token budget the three balanced scores were 434, 425 and 411. Across the last eight rounds and three seeds, balanced practice gained 25 fresh math answers and 21 story answers while losing 16 variable and 10 read answers. Each of these totals covers 192 probes per skill. The balanced schedule improved on both panels from rounds 129–192 to 193–256. The mean gains were 3.25 percentage points on frozen validation and 3.00 points on fresh questions. Both exceed the one-point practical threshold. Continue learning. Blind evaluation stays sealed.

[Curves](benchmarks/uniform256/curves.svg) · [Training and validation metrics](benchmarks/uniform256/rounds.csv) · [Matched token budgets](benchmarks/uniform256/paired.csv) · [Skill comparison](benchmarks/uniform256/trailing.csv) · [Stability](benchmarks/uniform256/stability.csv) · [Plateau checks](benchmarks/uniform256/decisions.json)

[Round 96 retrieval diagnostics](benchmarks/lookup96/README.md) measure what changes when only the requested key changes. [Experiment index](benchmarks/README.md).
