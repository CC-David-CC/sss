# Can two generated answers drive two different readers?

The [relay](paired/RELAY.md) connected one reader to the next on a
single path. Test a new graph on those same validation tables and
frozen 30M readers. Take the deterministic calls from the verified
private cache. This asks whether learned one-operation readers can
be recombined by a fixed external scheduler. The wiring and parity
rule are supplied. This is separate from learning a program inside
a model and from all previous stage gates.

## Four calls and two distinct roles

Use the 48 consecutive original relay tables in 12 disjoint quartets.
Each example has two independent requests to the first and second
tables. Exhaust both relation bits and both keys independently,
12 × 12 × 2 × 2 = 576 examples per quartet, 6,912 in total.
Denote their generated symbols after successful stops by x and y,
converted to key indices 0 through 11. Request key x on the third
table and key y on the fourth. In the independent condition the
two relation bits are fixed to 0 and 1. In the overlapping condition
the first relation is the parity of y and the second is one minus
the parity of x. Score the ordered pair of generated symbols and
both stops. An invalid upstream response fails the execution even
when a wire is disconnected for a diagnostic. Report upstream,
downstream and complete correctness separately.

Every downstream reader sees all 12 keys equally often. In the
overlapping condition each downstream role gets an equal number of
each relation for every key. Valid tables implement two permutations
with distinct outputs at each key. Verify by scanning the records
and by independently composing the software solver. Assert the
per-view marginal counts and all causal obligations before scoring.

* Recode the first source table alone by adding one to every payload
  modulo 12. Repeat separately on the second. The directly dependent
  answer must change in each graph. The other answer must stay fixed
  in the independent graph and change in the overlapping graph.
  Parity always flips, including on wraparound.
* Independently reorder each source, then both receiving tables.
  Also switch the first or second upstream request to the other
  relation and its unique key giving the same value. These five
  nuisance edits must keep both answers. All eight views including
  original travel together. The recodes preserve endpoint frequency.
  Do not supply a solver answer to any model.

## Intervene on wiring and replace modules

Cross all six frozen sources with all six receivers, including both
positive candidates, packet baseline, both sequence readers and the
new-stream failure. One model handles both upstream calls and another
handles both downstream calls. Use the existing 7311 and 7611 reads
and identities unchanged. Compare each graph with its correct wiring
and with the other graph's wiring at four logical calls per view.
In the overlapping graph also remove just the x-to-relation wire,
just y-to-relation and both by fixing the same bits as the independent
graph. Compare with both bits inverted and with a permutation of
cross-request bits by shifting each contributing source key by one
in its own 12-key cycle, separately within every quartet, relation
and view. This permutation preserves actual output frequencies. An
invalid partner fails the permuted execution. Report accidental
agreement. Do not merge missing outputs into a valid key.

Require the software solver at 100%, and inverted wiring with the
solver, constant and identity response controls at most 5% strict
under overlap. Keep a histogram-preserving permutation separate from
these controls because coincident parity can produce correct calls.
Primary measure is all four calls correct on all eight views in
the overlapping graph. Report both outputs correct on the original
and each intervention, both-correct contrasts, flips and erroneous
changes for each output. For a reusable interface require at least
90% strict on both homogeneous and both mixed positive candidates,
at most five points lost by substitution against each upstream
model paired with itself, and at least five points over each removal
and inverted control at overlap. Require at least five points over
each failed substitution in both positions. Use paired resampling
of the 12 quartets with all requests together, 2,000 draws with seed
7621. Give denominators, uncertainty, check all failed cells and
report both original practice regimes. Give logical and actual calls
and CPU cost separately. Cache replay gives no neural latency estimate.
This exploratory comparison uses repeated development data. A pass
cannot qualify any learned routing or independent transfer claim.

## Implementation

[Construction, independent checks and execution](../../../sss/suites/ascii_school/reader_fanout.py) · [Cases, removals, invalid replies and permutations](../../../sss_tests/test_reader_fanout.py)

A response with the wrong stop or a missing payload becomes invalid
before composition. The permuted condition draws the partner from
the same batch of upstream calls by adding one to the actual source
key modulo 12 within its table, order, relation and view. This uses
no extra inference. For the alternative path this rotates the new
key after the relation change. A flip requires two valid answers.
Report invalid pairs separately from valid pairs whose change status
disagrees with the oracle.

```sh
python -BS -m unittest sss_tests.test_reader_fanout sss_tests.test_reader_relay sss_tests.test_reader_chain
```
