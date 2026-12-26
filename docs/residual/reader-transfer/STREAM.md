# Can a packet reader keep changing requests?

The [cache test](CACHE.md) starts every switch with an intact bank.
Here each new read inherits actual changes made on earlier reads.
Test whether renewing two predicted records works over 16 switches,
whether the order of past requests matters and whether a reset can
rescue a failing bank. Keep all four frozen readers including the
two failed free-generation controls. Repeat is primary.

## Development panel

Use 48 new tables from validation indices 266016–266063. Apply all
[earlier exclusions](CACHE.md), check the earlier panel digests,
exclude its edited topologies too and recheck disjointness against
the 98,304-example packed practice stream. Use the first valid
attempt at each index. Balance support position, relation and
payload on the initial request. No protected assessment, fitting or
updates. Pin the table and ordered input digests before evaluation.

Each table provides eight parallel streams. Cross original and
permuted row order, original and recoded payloads, and two permutations
of the request history. Keep each physical table fixed for the entire
episode. The initial request Q appears again at 4, 8, 12 and 16.
In each block the two histories ask X Y C Q and Y X C Q. C differs
from Q just by key or just by relation, alternating across blocks
and counterbalanced across tables. Use eight distinct intervening
requests per table, chosen with C's relation, excluding Q and both
versions of C. Require every consecutive answer to change. Recoding
must change every answer, reordering must preserve it. Histories
use the same requests with identical frequency. At each return
both the current and preceding requests match across histories.
The generator may use facts to construct these contrasts. The
reader receives only the current query and its own fixed table,
cache and prior selector scores. No previous answer is fed back.

## Computation

Start from the ordinary neural decoder with its saved projected keys,
values and block-two location scores. Keep the architecture, two
threads, FP32, batch eight, deterministic execution and four endpoint
identities from [Cache](CACHE.md). Use a per-reader wall limit of
one hour and aggregate limit of four MB. Keep all banks and individual
responses in memory. Measure free generation through stop at every
request. Check that the saved bank replays the ordinary symbol and
stop, with first logits within absolute 0.0001 and relative 0.00001.
An independent scan must solve all 48 tables. Score blind, constant,
previous oracle response and a cyclic shift across tables. Require
at most two strict tables on each negative.

Execute the following interventions at every step. Share only the
two-block lookup and the initial cache across the evolving policies.
Apply the previous collision rule even when the selector is wrong.
Read every answer through the same neural decoder. Each sparse
policy computes two isolated records. Time the shared selector
separately from each private write and read.

* **Pair** rewrites both predicted addresses with new keys and values.
* **Single** updates only the new record. **Erase** also zeros the
  previous value. All unwritten records persist until overwritten.
* **Shift** moves both addresses by one. **Offset** moves only the
  previous address, skipping a collision.
* **Clean** applies Pair to the ordinary cache for the immediately
  preceding request. This expensive control measures how often
  old errors persist beyond a single transition.
* **Full** recomputes the entire forward for each new query.
  The sparse policies have no access to Full or Clean outcomes.
  Execute Full for the new request only after all sparse reads.

Each reader sees 384 initialization calls and 6,144 scored calls.
A sparse change projects 310 token positions across layers, including
the shared lookup, compared with 1,592 for the ordinary forward with
uncached stop. Give the timed costs separately. Clean requires its
own prior full cache. These CPU measurements cannot estimate GPU
throughput. Report the extra replay check separately.

## Outcomes and decisions

A strict block needs all eight views of four consecutive requests
answered correctly through stop. A retained table passes both final
blocks. Report all four blocks, gained, lost and retained counts,
whole episodes, answer counts, margin and top locations. Score
both correct and response flips for every adjacent switch, separately
for key and relation returns to Q, and every paired recoding, row
reordering and history comparison. Pair histories only at C and Q.
Track symbol or stop disagreements with Full at every switch.
Count the number of projected records with a maximum absolute
difference above 0.0001 from Full, including correct responses.

Use paired whole-table intervals on retained counts, 2,000 draws
of 48 with replacement from Random(7694), sorted indices 49 and
1,949. Require input, replay and hash checks and Full retention of
at least 44. The reuse test requires Pair retention of at least
44, five more than Shift and positive lower limit over Shift.
The separate second-address test also requires at least five
over Single and Offset with positive lower limits. Call accumulated
damage a lead only for Clean minus Pair of at least five with
positive lower limit. Report Erase descriptively. Report each
failed reader independently. These are explorations conditional
on frozen readers and a fixed external schedule.

## Execution

The reference implementation shares the initial ordinary pass,
then retains a separate bank for each intervention. Clean resets
before every change. Score queries in eight lanes per table. The
fixed orientation of each lane is row order, codebook and history,
with history changing fastest. The history comparison scores only
C and Q. The adjacent count includes the initial Q to first X or Y
transition. Report paired gains as Pair minus comparator. Reverse
both sign and interval endpoints for the damage test. Apply the
control and 44-family Pair requirements to both reuse decisions.

[Generator](../../../sss/suites/ascii_school/reader_stream.py) ·
[Input checks](../../../sss_tests/test_reader_stream.py) ·
[Runner](../../../sss_integration/reader_stream.py) ·
[Work and outcome checks](../../../sss_integration/test_reader_stream.py) ·
[Four checkpoints and input stream](WRITE-BUDGET.md#local-reproduction)

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -BS -m unittest sss_tests.test_reader_stream
python -B -m unittest sss_integration.test_reader_stream
python -Bu -m sss_integration.reader_stream "$ROOT" "$PACKED" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
```

The full exclusion pass replaced candidate 36 (zero based). The
48-table digest is
`b7d2a9cce4534e2077088d665dfa281834a06708b9fc02e975922e92a5649679`.
The digest of all 6,528 ordered inputs including setup is
`a458e6497551f0ba9502e6a5de3baa0d99b3d6725dd0126a1ca9a1c6b07df27f`.
Every execution rebuilds the exclusions and checks both identities
before scoring. The separate miniature tests use unrestricted
generator fixtures.

## Checking the aggregate

The [audit](../../../tools/residual/reader_stream.py) verifies the
frozen sources, exposure, costs, paired counts, retained outcomes,
first-step agreement of Pair and Clean and numerical replay gate.
[Tests](../../../sss_tests/test_reader_stream_audit.py) check both
directions of the damage contrast and impossible transitions.
Regenerating the intervals and private trajectories requires
the original executions. Only aggregate observations leave the run.

```sh
python -BS -m unittest sss_tests.test_reader_stream_audit
python -BS -m tools.residual.reader_stream "$RESULT" --source "$OUT"
python -BS -m tools.residual.reader_stream "$RESULT"
```
