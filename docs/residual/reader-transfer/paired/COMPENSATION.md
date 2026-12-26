# Which reads does the adapted model still need?

**Removing the sixth read cost one family after adaptation without
four, versus two after sham practice.** The primary difference on
48 new development families was −1 [−5, 2]. This fails the test
for extra dependence on six. Returning four to the adapted reader
did harm accuracy. With four restored, removing six cost 17 families
[10, 24]. With four still absent, the cost was only one [0, 3].
The effect of six depends on which other read is present.

[Locked test and execution](../COMPENSATION.md) ·
[Recovery histories](RECOVERY.md) ·
[Packet row](compensation-packet_route.json) ·
[Packet baseline](compensation-packet_baseline.json) ·
[Sequence row](compensation-sequence_route.json) ·
[Checks](../../../../sss_tests/test_reader_compensation.py)

## Hold weights fixed after 96 updates

Each history replays the same 768 practice examples from the same
7611 packet row parent. A removal zeros the projected prompt read
at the indicated block. Each row uses the same four wirings in
order. A family requires all eight generated answers and stops.

| Panel | Training removal | All present S | Remove four F | Remove six L | Remove both B | S−F | S−L | F−B |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| New | None | 47 | 0 | 45 | 0 | 47 | 2 | 0 |
| New | Four | 38 | 46 | 21 | 45 | −8 | 17 | 1 |
| Earlier fresh | None | 47 | 0 | 45 | 0 | 47 | 2 | 0 |
| Earlier fresh | Four | 36 | 48 | 27 | 47 | −12 | 9 | 1 |

Returning four lost eight successes [3, 14] and gained none on
the new panel. The secondary contrast between histories was 55
[50, 61] because four was essential for 47 sham successes. On the
earlier panel restoration lost 12 [6, 18] with no gains. The
primary again measured −1 [−5, 2], the secondary 59 [53, 65].
The two panels share models. The paired 95% bootstrap intervals
describe variation across families conditional on this experiment.
These exploratory results cannot show which pathway implements
the recovered computation. A near-zero removal cost on its own
leaves several possibilities, including redundant reads.

## New panel diagnostics

Fit counts the first 48 practice items, original counts unedited
questions, and the next two columns require both original and edit
correct. Margin is the mean true-answer margin on original requests.
The native fourth-block locator ranked the target first on all 48
originals in every wiring, including when its contribution was zero.

| Training removal | Wiring | Fit | Original | Relevant /144 | Nuisance /192 | All /384 | Margin |
|---|---|---:|---:|---:|---:|---:|---:|
| None | S | 48 | 48 | 144 | 191 | 383 | 9.81 |
| None | F | 21 | 26 | 39 | 81 | 184 | −0.51 |
| None | L | 48 | 48 | 142 | 191 | 381 | 9.11 |
| None | B | 21 | 26 | 39 | 77 | 182 | −0.27 |
| Four | S | 44 | 47 | 135 | 183 | 367 | 6.09 |
| Four | F | 47 | 48 | 144 | 190 | 382 | 9.26 |
| Four | L | 44 | 43 | 107 | 161 | 326 | 5.06 |
| Four | B | 47 | 48 | 143 | 190 | 381 | 8.92 |

Only the order edit caused errors with each history's practiced
wiring. The most common answer accounted for 38 and 39 of 384
calls respectively. Both negative readers had 2/48 practice fit
and zero strict families across both histories, wirings and panels.
They fail eligibility. Every solver scored 48 and every blind,
constant, dynamically wrong and permuted control scored zero.

## Reproduction and cost

Use design `13d4ecc`, adapter `183c0b0` and reducer `c05520f`
with the linked commands. The audit matched the recovery endpoint
and prior scores for every replay. CPU seconds below include
the elapsed time of the completed attempt only. The first sequence
four replay lost its connection after the endpoint reading and
produced no complete aggregate. A restart from the parent reproduced
the step-96 hash `ec77d4bb5d6d95e77dce95cbfcfd395afcfb0ba11528eadc14e260e28ab74503`.

| Reader | Sham replay / total | Four replay / total |
|---|---:|---:|
| Packet row | 224.51 / 560.77 | 209.03 / 546.85 |
| Packet baseline | 167.82 / 506.30 | 169.08 / 511.25 |
| Sequence row | 135.52 / 463.48 | 135.63 / 469.00 |

## Repeat reader on seed 7311

The [separate repeat reader](compensation-repeat.json) had little
dependence on four before adaptation. Removing it left 48/48 new
families correct. Returning it after adaptation cost zero. This
reader offers little opportunity to measure recovery from removing
four. Keep it separate from the primary packet row comparison.

| Panel | Training removal | S | F | L | B | S−F | S−L | F−B |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| New | None | 48 | 48 | 44 | 44 | 0 | 4 | 4 |
| New | Four | 48 | 48 | 43 | 43 | 0 | 5 | 5 |
| Earlier fresh | None | 48 | 48 | 47 | 46 | 0 | 1 | 2 |
| Earlier fresh | Four | 48 | 48 | 47 | 48 | 0 | 1 | 0 |

On new families, removing six without four after adaptation cost
five [1, 10]. Removing six with four after sham practice cost four
[1, 8]. The difference was +1 [0, 3] versus −1 [−3, 0] on the
earlier panel. The restoration contrast was 0 [0, 0] on the new
panel. Neither registered test passed on either panel.

All eight wirings retained 48/48 practice fit. On the new panel,
keeping six yielded 384/384 correct answers regardless of four.
Removing six yielded 378 after sham and 377 after adaptation,
with or without four. Corresponding both-correct counts were
139 and 138 of 144 relevant pairs and 187 of 192 nuisance pairs
in both histories. The fourth read ranked the target first on
27/48 and 30/48 originals respectively. All positive controls
solved 48 families and all negative controls solved zero.

The two CPU replays took 384.93 and 379.62 seconds, with total
elapsed times including probes of 732.35 and 718.65 seconds.
Check the aggregate against its earlier recovery record with

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_compensation "$D/compensation-repeat.json" repeat
python -BS -m unittest sss_tests.test_reader_compensation
```
