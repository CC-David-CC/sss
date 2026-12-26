# Early exposure and selective sharing

**Letting readers see the other request for 16 practice updates improved
later free decisions.** STE and exact gate credit each retained 576/576
strict groups with early access and 224 without it. Reader-conditioned
predicted credit improved from 224 to 434. All three exposed policies
finished with correct answers and opened exactly the needed gates on the
originals. Always sharing also retained 576. Selective use is measurable
here, with no demonstrated gain over always sharing in accuracy or speed.

[Protocol](../../../sss/suites/ascii_school/dnpa_exposure.py) ·
[Generator and oracle](../../../sss/suites/ascii_school/dnpa_share.py) ·
[Policy](../../../sss_integration/dnpa_share.py) ·
[Runner](../../../sss_integration/dnpa_share_train.py) ·
[Tests](../../../sss_integration/test_dnpa_exposure.py) ·
[Summary](summary.json) · [Curves](curves.jsonl)

## What changed

Revision `2d06c9c`, dnpa.v12 after [v11](../dnpa-v11/README.md).
Keep the mixed dependency rule, order, seeds, frozen v3 lookup and
decoder, digit selector, gate architecture, AdamW settings, 0.01 opening
charge and dense diagnostic work from v11. Use fresh graph families at
offset 132000, excluding prior waves and repeated last evaluation edges.
Practice on 1,536 originals in 96 batches of 16. Within each hop and
block of 192, balance tag, low request bits and operation pair jointly.
The three seeds 6201–6203 share 192 validation and 192 held-out graphs.
Each graph tests neither, both, first or second reader needing the other
request. Need equals operation XOR retrieved tag. The answer uses the
sibling low bit only when needed. See v11 for the exact ten inputs per
pattern, token targets and shuffle. Require both complete answers on all
40 inputs per graph. Free decisions are scored at every checkpoint.

Cross five credit rules with ordinary practice or forced open on updates
1–16 (marked +). In both cases train gates throughout. Always evaluate
the learned decision, including through step 16. A second measurement
on originals overrides access with all open, all closed or oracle while
holding the learned selector fixed. Record both readers correct, newly
correct pairs and previously correct pairs lost.

STE uses the local derivative. Exact uses the current open minus closed
token loss, exact for the expected Bernoulli gate objective with the soft
digit selector fixed. Reader predicts that difference for its role,
operation and tag. Shift inverts the operation. Mean pools all roles and
contexts. Discount prior sums and counts by 0.8 on each update. Predict
before settling that batch from both branches. Only the selected branch
teaches digit choice. This changes the forecast history from v11 for all
v12 predictions. Compare treatments within this wave. Zero keeps the
initial open gates and reproduces always exactly in practice.

Use seed 6199 and parent 6201 for calibration only. Select the first of
24, 32, 48, 64 after early access where oracle reaches at least 48 strict
validation groups and beats never by at least 20. At 24 oracle scored
192 and never zero. The fallback of 48 was unused. Freeze 0/24/96 before
held-out scoring. A retained group fails at 0 and passes at both 24 and
96. A loss passes at 24 and fails at 96. These are fresh evaluation
families with familiar rules. Replay supplies no additional samples.

## Fresh groups and cost

All arms start at zero. Each checkpoint has 576 graph-seed combinations.
Seconds sum training, diagnostics, validation, save and eight timed
held-out probes across seeds. Loss is mean practice cross entropy per
token for the last 32 updates.

| Arm | 8 | 16 | 24 | 32 | 48 | 64 | 96 | Lost | Retained by seed | Loss | Seconds | Kept/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| Always |56|482|576|576|576|576|576|0|192,192,192|.0005|3.656|157.5|
| Never |0|0|0|0|0|0|0|0|0,0,0|.2116|3.663|0|
| Oracle |242|576|576|576|576|576|576|0|192,192,192|.0005|3.688|156.2|
| Shuffle |0|102|117|144|144|144|144|0|48,21,48|.1110|3.670|31.9|
| Zero |56|482|576|576|576|576|576|0|192,192,192|.0005|3.671|156.9|
| STE |52|271|246|271|271|268|246|22|27,192,5|.0676|3.663|61.2|
| STE + |27|200|576|576|576|576|576|0|192,192,192|.0004|3.631|158.6|
| Exact |52|177|246|271|271|268|246|22|27,192,5|.0672|3.678|60.9|
| Exact + |27|341|576|576|576|576|576|0|192,192,192|.0004|3.654|157.6|
| Reader |0|177|246|271|436|433|411|22|27,192,5|.0307|3.685|60.8|
| Reader + |27|152|434|576|576|576|576|0|192,192,50|.0004|3.656|118.7|
| Shift |27|52|0|0|0|0|0|0|0,0,0|.2132|3.657|0|
| Shift + |27|27|0|0|0|0|0|0|0,0,0|.2172|3.690|0|
| Mean |0|219|384|384|413|576|576|0|192,192,0|.0024|3.678|104.4|
| Mean + |0|290|384|576|576|576|576|0|192,192,0|.0006|3.610|106.4|

Early exposure improved retention by 61.1 percentage points [59.0, 63.2]
for STE and exact, and 36.5 [34.7, 38.2] for reader. Reader + beat
shift + by 75.3 [73.3, 77.6] and mean + by 8.7 [6.6, 10.9], but trailed
always and exact + by 24.7 [22.4, 26.7]. The last two comparisons to
mean + and exact + hinge on seed 6203. Without exposure reader trailed
mean by 27.8 points. The prespecified practical threshold was five points.
Intervals resample 192 paired graph indices 2,000 times, sharing each draw
across seeds. They condition on three seeds and omit seed uncertainty.
## When does a reader use its sibling?

At 96, each need pattern requires all ten inputs, out of 576. On originals
there are 2,304 necessary and 2,304 unnecessary openings. Flip the sibling
bit in each direction on the same graph. Relevant counts require different
correct answers out of 2,304. Raw relevant flips equal these counts.
**Every arm** was correctly invariant on 2,304/2,304 nuisance pairs with
zero flips. The [curves](curves.jsonl) separate directions, graph edits,
state distances, gate changes and answer margins.

| Arm | Neither | Both | First only | Second only | Needed opens | Unneeded opens | Relevant |
|---|---:|---:|---:|---:|---:|---:|---:|
| Always, zero, mean, mean + |576|576|576|576|2304|2304|2304|
| Oracle, STE +, exact +, reader + |576|576|576|576|2304|0|2304|
| Never |189|0|0|0|0|0|0|
| Shuffle |345|144|223|218|1152|1152|1152|
| STE, exact |438|384|293|293|1536|0|1536|
| Reader |507|480|435|434|1920|0|1920|
| Shift |189|0|0|0|0|2304|0|
| Shift + |211|0|0|0|0|2304|0|

At 24, reader + opened 2,112 necessary and 576 unnecessary gates. It
got 2,208 of 2,304 original pairs right. Forcing all gates open at the
same weights recovered the missing 96 and lost none. In contrast, at 96
forcing open recovered zero and lost 432, 408 and 168 original pairs
for ordinary STE, exact and reader. Even the oracle override lost 240,
168 and 120 with zero rescues. On those trajectories the selector itself
had failed to learn some uses. Shift + recovered 960 with zero losses
when forced open at 96. Forcing closed cost reader + 984 pairs.

Reader + forecast cosine to the actual open-minus-closed difference
averaged 0.607 over seeds for the final 32 updates. Shifted and global
mean shadow estimates on those same states scored −0.018 and 0.430.
After the opening charge, signs agreed on 2,710, 362 and 1,206 of 3,072
practice decisions. This is synchronous prediction. The comparison
does not estimate unlocked training speed.

## Limits and reproduction

Dense compute and exposures to practice graphs were matched. The number
of visible sibling bits varied. STE, exact and reader used 3,412, 3,491,
3,894 of 9,216 practice opportunities without intervention and 5,395,
5,470, 5,527 with it. Thus the benefit could reflect total exposure as
well as its timing. A count-matched schedule would separate those effects.
Practice fit improved substantially, leaving no evidence for a separate
regularization benefit. The fixed upper digit selections and frozen
retrieval limit generalization. Level 0 and session lessons are unsupported
by this specialist. No earlier results or qualification rules changed.

Peak allocation was 205,995,520 bytes. Timings exclude setup, generation,
warmup, parent training, practice reconstruction and archive. Complete
training and replay commands took about 67 and 83 seconds. All 45 replays
matched practice events, validation, model, optimizer and RNG. Restarting
open_reader at 8 reproduced step 16. Use the [v11 environment](../dnpa-v11/README.md#reproduction)
and fresh ROOT. The [reducer](../../../sss/suites/ascii_school/dnpa_share_report.py)
requires the private masks to reproduce exact intersections.
The [audit](../../../tools/residual/audit_dnpa_v12.py) checks regenerated
panel identities, paired bounds, exposure and intervention counts.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_exposure sss_integration.test_dnpa_share sss_integration.test_dnpa_interference sss_integration.test_dnpa_compose
mkdir "$ROOT"
for phase in pilot train probe; do
  python -Bu -m sss_integration.dnpa_share_train "$phase" "$V2" "$V3" "$ROOT/study" --exposure --device cuda --reserve "$RESERVE"
done
python -BS -m sss.suites.ascii_school.dnpa_share_report "$ROOT/study" "$ROOT/summary" --exposure
python -BS -m tools.residual.audit_dnpa_v12
python -BS -m unittest sss_tests.test_ascii_levels sss_tests.test_dnpa_v11_evidence sss_tests.test_dnpa_v12_evidence
```
