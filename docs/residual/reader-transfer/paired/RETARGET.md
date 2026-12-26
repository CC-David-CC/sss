# A trained location helper selected both records on fresh tables

**Repeat solved all 48 families** when its helper chose two records
to rewrite. A single rewrite solved two, as did an equal-size rewrite
that moved the second write to a different row. The network supplied
both addresses without receiving a correct location. An external
procedure still supplied the decision to rewrite, both requests and
the rule for combining predictions.

[Preregistration f8ec2b0](../RETARGET.md) ·
[Original intervention](REFRESH.md) ·
[New tables](../../../../sss/suites/ascii_school/reader_retarget.py) ·
[Crossing and oracle](../../../../sss/suites/ascii_school/reader_crossing.py) ·
[Execution 97413d4](../../../../sss_integration/reader_retarget.py) ·
[Results](retarget1.json) ·
[Audit 46365f9](../../../../tools/residual/reader_retarget.py) ·
[Scoring tests](../../../../sss_tests/test_reader_retarget.py)

## Which addresses mattered?

Repeat is the frozen 7311 packet model taught on repeated practice.
On 48 fresh development families it answered all 768 ordinary
questions and all 768 recomputed controls. The same reader with
values written for another request on a recoded table answered 360
of 768 and solved zero complete families. A family requires all 16
answers with stop across key, relation, payload and order edits.

Its final auxiliary location logits identified both current and
previous records on 768/768 calls. Rewriting both with the current
header recovered every answer. This gave 192/192 both correct on
key changes, 192/192 on relation changes, 384/384 on payload changes
and 384/384 on order pairs. Every relevant edit flipped the answer.
No order edit flipped it. Both the single rewrite and the offset
control lost 46 families [43, 48] compared with the two relevant
writes, with no gains. Giving the true pair reproduced the helper
result. Giving the true current row and an unrelated third row
solved only two families.

Native attention at block four chose the correct first location
702 times and initially chose the same record twice on 64 calls.
After collision resolution it got both records in the right order
674 times and as an unordered set 701 times. It recovered 761 answers
and 43 families, one short of the required 44. Compared with native
selection, helper selection gained five families [1, 10] and lost
none. Intervals use 2,000 paired resamples of these 48 families.
They omit variation over training seeds.

Row is the frozen 7611 model with native row supervision. Both
selectors identified every record on the fresh panel. A single
write recovered 44 complete families versus zero when shifted.
Two writes recovered 47. The paired lower limit for the additional
three was zero. Row passed the single-write test only.

## Location and use

The 7611 packet baseline supplies a counterexample to the idea
that successful address selection is sufficient. Its helper also
chose both addresses correctly on 768/768 calls. Recomputing both
led to 66/768 correct answers, exactly matching the oracle pair.
Even the ordinary forward scored only 66/768. No wiring solved a
complete family. Native selection got just 26 ordered pairs and
had 484 initial collisions.

| Reader | Free | Stale | Helper single | Helper shift | Helper dual | Helper offset | Native dual |
|---|---:|---:|---:|---:|---:|---:|---:|
| Repeat | 768 | 360 | 520 | 363 | 768 | 516 | 761 |
| Row | 768 | 449 | 764 | 451 | 767 | 764 | 767 |
| Baseline | 66 | 67 | 65 | 71 | 66 | 69 | 70 |
| New | 54 | 54 | 54 | 54 | 54 | 54 | 54 |

Counts are correct generated answers including stop out of 768.
New is the 7311 reader trained on changing practice examples.
It picked both correct addresses on every call with the helper
and 274 times in order with native selection. It scored 54/768
under all 16 policies and never solved a complete family. After
two helper writes it never flipped on key, relation or payload
edits. It retained the correct answer on only 27/384 order pairs.
Both negative readers failed the free-answer requirement.

On Repeat the single helper write was sufficient for **both
answers on all 192 key pairs** but only 31/192 relation pairs and
213/384 payload pairs. It also flipped on 24/384 harmless order
pairs. Rewriting the previously selected record as well removed
all these failures. On Row the single write gave 192, 188 and
380 both correct with four order flips. The 44-family single-write
gain over the shifted address had interval [40, 47] for both
selectors, with no losses. All four readers passed the scan and
control checks. Each stale-header sham reproduced the crossed
condition and full recomputation reproduced free generation.

## Margins and costs

Mean true-answer logit margin over the highest alternative across
all 768 calls, before generating stop, is given below. Positive
mean margin alone does not imply solving complete families.

| Reader | Free | Stale | Helper single | Helper dual | Helper offset |
|---|---:|---:|---:|---:|---:|
| Repeat | 19.26 | −4.61 | 6.92 | 18.74 | 6.92 |
| Row | 9.71 | 0.90 | 9.52 | 9.58 | 9.53 |
| Baseline | −0.24 | −0.24 | −0.25 | −0.24 | −0.25 |
| New | −0.04 | −0.04 | −0.04 | −0.04 | −0.04 |

Elapsed seconds on CPU include shared selection once per reader.
Per-policy times exclude that shared step. Total covers all
16 policies, construction, selection and identity checks.

| Reader | Selection | Free | Helper dual | Helper offset | Total |
|---|---:|---:|---:|---:|---:|
| Repeat | 36.14 | 71.64 | 78.95 | 79.18 | 1,278.45 |
| Row | 35.25 | 70.20 | 76.17 | 76.26 | 1,242.55 |
| Baseline | 36.77 | 80.02 | 85.20 | 84.70 | 1,397.95 |
| New | 35.99 | 70.40 | 74.25 | 75.32 | 1,234.19 |

Use the [locked generator and execution commands](../RETARGET.md#execution).
The fresh development fingerprint is
`ff39ffdabb93b894387476a1593938860084c0438f7739957433ec2e3831b571`.
The two addresses were selected using the existing helper
on two available requests. These results establish a usable
selection mechanism for this assisted task on Repeat. Whether a
reader can learn when to issue those requests, how many writes
to make, or how to share updates across future consumers remains
open. The contrast between selectors uses one frozen network
and provides no estimate of the benefit of teaching a helper.

## Additional split audit

The original exclusions used the first practice epoch shared by
Repeat and New. The [full-stream check](../../../../tools/residual/reader_overlap.py)
found **5 of 48** original graph topologies in later practice for
New, zero in the shared epoch, and zero identical token inputs
across the 768 calls and 98,304 practice examples. Topology here
ignores row order, payloads and entity names. For New only, treat
this as a mixed panel. It scored zero complete groups on both
the 43 unseen and five overlapping graphs under every policy.
All 768 ordered helper choices were right on that reader, including
688/688 on unseen graphs. The other three readers never trained on
the additional stream. This qualification leaves their original
comparisons unchanged. The [budget follow-up](../WRITE-BUDGET.md)
excludes the entire stream before inference.

Use the [packed practice generator](../../structured-teaching/delayed/README.md#local-replay)
then run the following check.

```sh
python -BS -m tools.residual.reader_overlap "$ROOT/practice.bin"
```
