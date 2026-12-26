# Relearning after a prompt read is removed

The 7611 packet reader with row supervision went from **1 to 48 of
48 fresh families** during 96 answer-only updates without its block
four prompt read. Putting the read back immediately lost 12 families.
At update 24 the modified reader solved only 19. **No policy passed
the sustained recovery or substitution test.**

[Design and commands](../RECOVERY.md) ·
[Row supervision](recover-packet_route.json) ·
[Packet baseline](recover-packet_baseline.json) ·
[Sequence with row supervision](recover-sequence_route.json) ·
[Audit](../../../../tools/residual/reader_recovery.py) ·
[Tests](../../../../sss_tests/test_reader_recovery.py)

## What broke and what came back?

Every number below requires eight correct generated answers with
stop on the same table. The four readings are immediately after
intervention, after 24 and 96 updates with that wiring, and after
putting the original wiring back at unchanged weights. The last
column in each panel counts sham successes damaged immediately
and recovered at **both** later training readings.

| Policy | Fresh 0 → 24 → 96 → restored | Sustained | Original 0 → 24 → 96 → restored | Sustained |
|---|---|---:|---|---:|
| Sham | 48 → 48 → 47 → 47 | 0 | 47 → 47 → 46 → 46 | 0 |
| Remove four | 1 → 19 → 48 → 36 | 18 | 0 → 16 → 45 → 34 | 13 |
| Remove six | 47 → 16 → 47 → 46 | 0 | 46 → 19 → 46 → 46 | 0 |
| Remove both | 1 → 16 → 32 → 36 | 12 | 1 → 5 → 35 → 30 | 4 |
| Substitute three for four | 0 → 0 → 16 → 9 | 0 | 1 → 0 → 21 → 5 | 0 |
| Permute substitute features | 1 → 14 → 29 → 18 | 7 | 0 → 17 → 25 → 21 | 9 |

On the fresh panel the immediate losses versus sham were 47
[44, 48] for four, 1 [0, 3] for six and 47 [44, 48] for both.
Removing both cost zero additional families [0, 0] over four and
46 [43, 48] over six. Initial performance with four removed was
already near floor. There is little room for further damage there.
Removing six alone looked relatively safe until adaptation lost
31 families [24, 37] by update 24. Continued sham lost none by then.

Removing four gained 18 [11, 24] by 24 and 47 [44, 48] by 96.
The later high score does not meet the requirement of 44 at both
updates. Restoration then lost 12 [6, 18] with zero gains. The
original panel also regressed on restoration, with 12 losses and
one gain. These changes are consistent with the reader adapting to
the modified computation. They leave open which later operations
now carry the evidence.

Reusing block three gave one fewer fresh success [−4, 0] at zero
than either removing four or permuting the reused features. At
96 it trailed removal by 32 [26, 38] and permutation by 13 [5, 20].
The substitute also changed credit through block three in practice.
These are effects of the whole policy. Intervals resample the
48 matched families 2,000 times, conditional on a single parent and
training order. They give no protection against search across policies.

## Location, use and collapse

With four removed, the top native row at four remained correct on
all 48 unedited fresh queries at every reading. This read's output
contribution was zero during the intervention. The mean true-answer
logit margin on unedited queries went from −2.83 to 3.52 to 8.94,
then fell to 5.92 on restoration.

| Four removed | Correct of 384 | Relevant both of 144 | Relevant flips | Nuisance both of 192 | Nuisance flips |
|---|---:|---:|---:|---:|---:|
| Immediate | 147 | 18 | 132 | 70 | 18 |
| 24 | 319 | 99 | 137 | 147 | 25 |
| 96 | 384 | 144 | 144 | 192 | 0 |
| Restored | 366 | 133 | 143 | 178 | 9 |

Flipping under relevant changes was common even at the damaged
start. Simultaneous correctness exposed the failure. At the end,
all 12 outputs were used and every causal and nuisance pair passed
before restoration. Fit on the first 48 new practice inputs was
21, 39, 47 and 44 at those four readings.

Both negative learners scored zero complete families for all
policies, times and panels. The packet baseline produced just one
answer across 384 fresh calls at 96 under every policy, scoring
34/384. The sequence reader used one to three answers by 96, with
the most common accounting for 273 to 384 calls. Neither reader
qualified for recovery analysis. Solver and negative controls passed
on both panels. The original free and single-removal scores matched
the earlier archived assessments.

## Receipts and limits

Use the [frozen protocol](../RECOVERY.md#reproduction), execution
`24fc825`, reducer with timing correction `580073c`, and the 7611
parents from [the credit comparison](CREDIT.md). All 18 clones
passed split restart. Each saw the same 768 new examples once.
No hint gradients or held-out examples were used. Training and total
elapsed seconds on CPU are given separately. Total includes evaluation of
both panels, setup, restart, input checks and restoration.

| Policy | Packet row train / total | Packet baseline train / total | Sequence row train / total |
|---|---:|---:|---:|
| Sham | 211.53 / 541.96 | 161.38 / 490.81 | 127.29 / 448.60 |
| Four | 189.73 / 512.61 | 147.26 / 470.28 | 132.60 / 458.82 |
| Six | 203.90 / 538.31 | 179.22 / 516.59 | 129.30 / 461.24 |
| Both | 209.16 / 546.97 | 171.46 / 510.09 | 128.01 / 457.30 |
| Substitute | 180.13 / 512.34 | 164.88 / 496.78 | 129.65 / 454.23 |
| Permuted | 196.63 / 527.02 | 166.33 / 498.70 | 131.25 / 453.18 |

## Independent repeated-practice reader

The [7311 repeat reader](recover-repeat.json) showed almost no
immediate damage on fresh families. Neither substitution nor
recovery qualified. Even the permuted replacement produced
perfect scores. This panel cannot discriminate substitutions
for this parent. Its different training history and seed prevent
attributing the difference from 7611 to either one alone.

| Policy | Fresh 0 → 24 → 96 → restored | Sustained | Original 0 → 24 → 96 → restored | Sustained | CPU train / total seconds |
|---|---|---:|---|---:|---:|
| Sham | 48 → 48 → 48 → 48 | 0 | 48 → 48 → 47 → 47 | 0 | 372.83 / 716.27 |
| Remove four | 48 → 48 → 48 → 48 | 0 | 48 → 48 → 48 → 47 | 0 | 373.44 / 716.19 |
| Remove six | 48 → 48 → 46 → 46 | 0 | 47 → 48 → 45 → 45 | 1 | 362.96 / 712.48 |
| Remove both | 47 → 40 → 47 → 48 | 1 | 47 → 45 → 48 → 48 | 1 | 365.77 / 700.00 |
| Substitute | 48 → 48 → 48 → 48 | 0 | 48 → 48 → 48 → 48 | 0 | 369.65 / 703.59 |
| Permuted | 48 → 48 → 48 → 48 | 0 | 48 → 48 → 48 → 48 | 0 | 360.25 / 697.88 |

For joint removal the immediate cost was one fresh family [0, 3].
Another 24 updates lost eight families and gained one, a net
change of −7 [−13, −2]. From 24 to 96 the reader gained eight
and lost one, +7 [2, 13]. These trajectories occurred at 48/48
practice fit at each reading. Relevant pairs both correct went
144 → 135 → 143 of 144 and nuisance pairs 191 → 186 → 192 of
192. The equal initial and final strict totals conceal turnover.

All six completed clones passed the same split and control checks
as above. The first joint removal attempt ended with exit 143
after update 24. Its time is excluded. The complete retry from
the same parent matched the recorded initial and 24-update counts
on both panels. [Fixed-weight probes](COMPENSATION.md) distinguish
changes during relearning from immediate changes at a common endpoint.
