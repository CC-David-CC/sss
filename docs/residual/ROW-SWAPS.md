# When a model copies a value, did it follow the key?

[Three-seed measurements and table intervals](fixture-v1/displacement.json) · [Earlier controls](LOOKUP.md) · [Long training](DENSE512.md) · [Panel design](../../sss/suites/ascii_school/displacement.py) · [Scoring](../../sss_integration/ascii_displacement.py)

**The strongest evidence is for learning to copy a complete value. Selecting the right value remains a separate problem.** At round 512 the three models copied a whole six-character row value in 551 of 1,728 requests. Only 90 of those copies matched the requested key (16.33%). Choosing among six values independently of the key would give 16.67% on average. A chance-like average alone cannot identify how the model arrived at each prediction.

| Characters | Round | Right row | Another row | No complete row matched | All six right / 288 | Same predicted initial for all keys / 288 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 256 | 90 | 440 | 1,198 | 0 | 130 |
| 1 | 512 | 34 | 184 | 1,510 | 0 | 111 |
| 6 | 256 | 85 | 425 | 1,218 | 0 | 241 |
| 6 | 512 | 90 | 461 | 1,177 | 0 | 221 |

The apparent improvement on long answers is only +0.29 percentage points in exact accuracy (95% table interval −0.64 to +1.16). Shortening every value to one character did not repair the failure. Exact accuracy on that variant fell 3.24 points (−4.17 to −2.26). The shorter task also changes prompt length and row spacing. Length effects alone cannot isolate a copying mechanism.

## Which seeds learned which behavior?

| Seed | Round | Exact / 576 | Copied wrong row | Right before and after moving rows / 288 | Correct initial / 576 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4201 | 256 | 39 | 206 | 4 | 48 |
| 4201 | 512 | 43 | 225 | 6 | 50 |
| 4202 | 256 | 46 | 219 | 2 | 55 |
| 4202 | 512 | 47 | 236 | 6 | 54 |
| 4203 | 256 | 0 | 0 | 0 | 57 |
| 4203 | 512 | 0 | 0 | 0 | 57 |

The table above covers six-character values only. Seed 4203 got the first character right more often than either other model at round 512. It never matched a complete value, even a wrong one. Possible causes include an early stop, suffix errors and a missing final delimiter. This diagnostic leaves them unresolved.

## Matched intervention and uncertainty

Use 48 development tables with six distinct keys and distinct initial value characters. Ask for each key, swap the top and bottom three rows as complete pairs and repeat. Shorten all values to their first character and repeat both orders. The requested key, target identity and pairings are fixed across the row swap. Each model receives 1,152 requests. All 6,912 requests use plain text without tool schemas, tool execution or training. The published aggregates contain no prompts or answers.

For every query, the initial greedy prediction selects at most one possible row. Score that candidate under the same prompt by checking every causal argmax through the final delimiter. Any deviation excludes a complete match. Reject a change in initial logits beyond tolerance or any change of the first predicted token when changing the candidate suffix. Also check a prefix-only pass on every eighth table in each condition. A second replay must reproduce the prior checkpoint, input ordering, probabilities and counts before adding the alternate-row score. The first scoring revision was c054181 and the independent expanded replay used 3930d32. The same FP32 CPU backend was used throughout.

The key advantage is the exact rate minus the mean exact rate obtained by assigning the other five keys to each answer. It equals 100 times (right − wrong / 5) divided by the number of requests, in percentage points. The six-character advantage at round 512 was −0.127 points (−0.498 to +0.266). The interval spans zero. For the initial probability advantage, the round-512 minus round-256 estimate is −0.144 points (−0.239 to −0.045). This exploratory secondary comparison has no multiplicity adjustment.

Resample entire original tables with replacement 4,000 times using seed 524128. Keep both row orders, all six keys, all three model seeds and both rounds paired in each comparison. The intervals describe table variation conditional on the trained models. Three seeds, repeated panels and multiple exploratory outcomes limit generalization. No plateau or proof of model capacity follows.

## Reproduce

Use the two source revisions above, the same single-core PyTorch CPU configuration as the [earlier replay](LOOKUP.md) and independent read-only sealed parent copies for seeds 4201, 4202 and 4203 at 256 and 512. Use separate empty destinations for each pass. As an example, the 4201 inputs are in 4201-256 and 4201-512 under the parent root. The parent hashes are fixed in displacement.py. Use the same seed and paths in both isolated environments.

```sh
# At c054181 for each seed
taskset -c "$CORE" python -m sss_integration.ascii_displacement "$PARENTS" "$OUT/move-$SEED" --seed "$SEED"
# At 3930d32 for each seed
taskset -c "$CORE" python -m sss_integration.ascii_displacement "$PARENTS" "$OUT/copy-$SEED" --seed "$SEED"
# At the review tip after both passes on all seeds
python -c 'import json,sys,pathlib; from sss.suites.ascii_school.row_analysis import checked,summarize; print(json.dumps(checked(summarize(pathlib.Path(sys.argv[1]))),indent=2))' "$OUT"
```

## Moving the question below the table

The [round-512 position screen](fixture-v1/position.json) moved the same question below the same six rows. It preserved the prompt length, target, token mask and original row order. The before condition reproduced the independent controls for all 864 requests. This subset uses just one row order, so its denominator is half that of the earlier test.

| Seed | Correct first letter before / after | Exact before / after | Tables with one predicted initial before / after |
| ---: | ---: | ---: | ---: |
| 4201 | 22 / 11 | 20 / 3 | 40 / 22 |
| 4202 | 30 / 11 | 25 / 1 | 33 / 15 |
| 4203 | 32 / 5 | 0 / 0 | 41 / 17 |
| All | 84 / 27 | 45 / 4 | 114 / 54 |

Moving the question made outputs more varied, yet exact accuracy fell from 45/864 to 4/864. All 45 previously correct answers were lost. Four different requests became correct. The table-paired difference was −4.75 percentage points (95% bootstrap interval −5.90 to −3.59, conditional on these three models). The intervention changes both the instruction order and its distance from the answer. A future distance test should vary only the spacing while keeping the instruction order fixed.

Seed 4203 reveals a second failure. In the original order it got 32 first characters right but never completed the value. After a correct initial, 23 predictions missed character two, one stopped immediately, six missed character three and two missed character four. The reporter counts only the first divergence. In the JSON, char0 means a wrong first character, stop1 means termination after one correct character, and complete requires the correct delimiter.

Use ab2b0f9 for the additional replay on all three sealed models, then run the [aggregate verifier](../../tools/residual/position_receipt.py) at the review tip. Keep the earlier copy directories available read-only. No training or blind tasks are involved.

```sh
for SEED in 4201 4202 4203
do
  taskset -c "$CORE" python -m sss_integration.ascii_displacement \
    "$PARENTS" "$OUT/position-$SEED" --seed "$SEED" --query-position || exit 1
done
python -m tools.residual.position_receipt "$OUT" "$REPORT/position.json"
```
