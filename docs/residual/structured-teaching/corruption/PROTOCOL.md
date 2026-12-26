# What changes when we train on blind and shuffled inputs?

The [earlier study](../delayed/UPDATE-7311.md) changed the input during assessment. This development extension changes the input at **every training presentation**. It uses the same repeated 768 graphs, taught 30,451,712-parameter packet and sequence models, batch of eight, FP32, clipping and AdamW. Measure all scheduled steps through 12,288. Record an unobserved crossing as “through the last measured update” and include every run in the denominator.

| Condition | Training inputs | Supervision |
|---|---|---|
| Clean | Original request and table | Original answer, stop and row signals |
| Blind | All fields including the request masked, same final prompt | Original targets |
| Shuffled | Same request, another graph's table, cyclic donor after every epoch shuffle | Original targets |
| Reorder | Same valid evidence with a new row order | Original answer with row targets moved to match |

Blind inputs are identical across examples. A deterministic reader cannot solve a family that requires its answer to change under an edit it cannot observe. A shuffled table can agree by chance. A correct complete group under blind input signals a failed control. The valid reordering checks a different hypothesis, robustness to serialization.

Measure the clean one-, four- and 24-record tasks, then each input intervention on the 24-record task. Always score all views and the generated stop. At the final checkpoint evaluate on 96 additional reserved graph groups after excluding the earlier replication and confirmation panels. Fingerprint `c98c10f95ba2ded87b715f918283430dc64ff01a2f2d6703c62ec9b4c7167288`. The scale tests share one task. Neither arithmetic nor general language transfer follows from them.

Independently cross the two initializations 7310 and 7311 with the two example-order seeds at the same budget and device on the clean taught packet model. Hold each factor fixed in turn. This distinguishes weight, order and interaction effects within these four cells. It cannot estimate a population failure probability. Record additional seeds separately. Compare against earlier devices descriptively.

[Runner](../../../../sss_integration/structured_corruption.py) · [Tests](../../../../sss_integration/test_structured_corruption.py)

```sh
python -B -m unittest sss_integration.test_structured_corruption
export CUBLAS_WORKSPACE_CONFIG=:4096:8
for arm in clean blind shuffled reorder; do
  python -Bu -m sss_integration.structured_corruption "$OUT/$arm" packet 7311 7311 "$arm" --device cuda
done
```

[First matched packet results and CPU controls](RESULTS.md)
