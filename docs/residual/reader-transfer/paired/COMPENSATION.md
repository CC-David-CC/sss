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

The separate repeat parent is pending. No seed-level inference.
