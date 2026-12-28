# When did both steps start working?

**The same training budget produced very different two-call skills.** After 49,152 updates, an external caller got both reads right on **564, 531 and 555** of 576 fresh B→A questions with the three interleaved packet readers. With the same practice batches presented in stages it got **14, 4 and 4**. Giving the interleaved readers both instructions at once left **zero** complete B→A groups correct at both final checks in every seed.

The caller asks B for a value, converts the answer to a key and asks A a separate question. Each response must include the right symbol and stop. B followed by A was withheld from training. The external caller supplies the order of operations. The reader has to supply the information that links them.

![Both correct stopped reads by schedule and seed on fresh tables](call-windows-fresh.svg)

[Validation chart](call-windows-validation.svg) · [All 324 comparisons](call-windows.csv) · [Registered task and criteria](../../SUBSTEPS.md) · [Earlier two-call results](CALLS-49152.md)

## One reader made a late jump

With interleaving, packet seed 7613 went from **3 to 531** correct two-call paths on fresh tables between 36,864 and 49,152 updates. How much of that change could have come from getting just one of the two operations right?

| Component on the 576 original questions | 36,864 | 49,152 |
| --- | ---: | ---: |
| B returned the correct stopped value | 49 | 537 |
| A answered correctly at the true next key | 46 | 570 |
| Both passed | 3 | 531 |
| Only B passed | 46 | 6 |
| Only A passed | 43 | 39 |
| Neither passed | 484 | 0 |
| Both passed on all six views | 0 | 420 |

At most 92 starts had even one working component at the earlier check. So **at least 439** of the 531 successful paths had failed **both** components earlier. At least 328 of the 420 complete groups came from those same 484 starts. On validation, successful paths rose from 5 to 522, with at least 420 moving from neither component to both. The figures come from saved counts. They do not identify which starts changed or when the change occurred within the interval.

The last score counts a new success. Retention asks whether the same complete group was correct at both checks. This reader retained **zero** complete groups in that interval. Another reading would be needed to test whether those gains lasted. The jump alone does not establish a delayed change after fitting practice.

## When practice switched, both components often failed together

In the staged schedule, readers finished the field lessons at 24,576 updates. They then practiced two-step questions without standalone lessons. The table follows the two component tests across that change. Each row uses the value caller on 576 fresh starts.

| Packet seed | Both at 24,576 | Both at 36,864 | Both to neither, fresh | Both to neither, validation |
| ---: | ---: | ---: | ---: | ---: |
| 7612 | 561 | 2 | 472–487 | 463–472 |
| 7613 | 574 | 3 | 485–487 | 495–497 |
| 7614 | 573 | 5 | 486–489 | 485 |

A wrong B response could prevent A from seeing the right key. Here we check A **at the correct key** even when B failed. On at least 472 fresh starts per packet seed, both individual answers had worked earlier and neither worked later under these prompts. Repairing the transition alone leaves the A errors. This test cannot show whether the reader still represents the answer internally or could return it with different instructions.

## What should we keep testing?

At equal final cost in training examples, changing the schedule helped every packet seed make two separate calls. The sequence controls also show substantial gains for two seeds. Their third seed, 7614, still passed only four fresh originals with the value caller. We should continue to measure the individual operations during composition practice, keep the ordinary two-operation prompt, and test what happens when the model has to issue its own second request.

| Interleaved reader | Fresh originals at 49,152 | Fresh complete at 49,152 | Fresh retained | Validation retained | Fresh retained using key prompt | Fresh retained with both instructions together |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Packet 7612 | 564 | 556 | 536 | 546 | 501 | 0 |
| Packet 7613 | 531 | 420 | 0 | 0 | 0 | 0 |
| Packet 7614 | 555 | 512 | 475 | 462 | 435 | 0 |
| Sequence 7612 | 556 | 497 | 206 | 206 | 206 | 0 |
| Sequence 7613 | 568 | 547 | 510 | 482 | 474 | 0 |
| Sequence 7614 | 4 | 0 | 0 | 0 | 0 | 0 |

Each column is out of 576. The first four use the value caller. The fifth asks B directly for the next key. A complete path needs both calls on the original, changed key, reordered records, each instruction change and an alternative path. The last column requires the reader to give the right stopped final answer on all six views with both instructions in one request. The retention columns compare 36,864 with 49,152. Only the value caller with packet seed 7612 cleared the registered 90% mark on both panels. These repeatedly examined development panels provide no independent confirmation.

## What was held fixed?

This is a retrospective calculation on the [packet](INTERLEAVED-PACKET-49152.md) and [sequence](INTERLEAVED-SEQUENCE-49152.md) runs. For each seed, the staged and interleaved histories matched initial weights within architecture, training positions, task counts and the ordered batches within each task at the final boundary. Each had 12,288 single-read, 12,288 field and 24,576 composition updates. Interleaving repeated one single, one field and two composition updates. Earlier boundaries differ in task exposure. The direct control spent all 49,152 updates on composition. Wall time and the extra cost of a caller are separate from the number of training examples.

The exported controls include the final answer when the caller shifts the emitted key or uses the original starting key. For interleaved packet 7613 at 49,152 they scored 27 and 38 fresh finals. The normal caller had 531 finals and all 531 followed a correct first read. The CSV separates correct finals reached after a failed first read. It includes both first prompts, all three schedules, both architectures, all seeds, three adjacent intervals and all three panels. No new training or inference entered this comparison.

## How the bounds work

For each table, the correct B keys visit every A input once. The [component check](KEY-EMISSION.md) verifies this permutation and counts A on the required inputs from the full standalone census. This is a diagnostic of A. The free caller still uses B’s actual emitted symbol. On each BA original, the number passing both is observed. Subtracting it from each individual pass count gives the two single-component categories. The rest failed both.

Let N be the starts, C the earlier count failing both components, P the later count passing both, and K the number of strict paths retained. Of the P later successes, at least max(0, C + P − N) and at most min(C, P − K) came from C. The earlier strict set excludes C. Newly strict starts must fit outside the earlier strict set. If they outnumber the remaining space outside C, the excess raises the lower bound. Reversing time gives the loss bounds. The intervals express missing overlap information. The [tests](../../../../../sss_tests/test_reader_call_windows.py) check every reachable pair of these bounds on four starts.

Run locally from the repository root.

```sh
D=docs/residual/reader-transfer/paired/substeps
python -BS -m unittest sss_tests.test_reader_call_windows sss_tests.test_reader_call_windows_plot
python -BS -m tools.residual.reader_call_windows | cmp - "$D/call-windows.csv"
for panel in fresh validation
do
  python -BS -m tools.residual.reader_call_windows_plot "$D/call-windows.csv" "$panel" | cmp - "$D/call-windows-$panel.svg"
done
```
