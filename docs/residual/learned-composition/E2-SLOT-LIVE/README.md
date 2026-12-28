# Can a learned caller choose the instruction and reuse the returned key?

**Teaching the controller which instruction to read during practice
raised retained B-then-A success from zero to 571–576 of 576 groups.**
All three seeds passed the 90% retention threshold for both withheld
and familiar orders on validation and fresh tables. The learned callers
chose the operations independently at both readings. Changing the key
passed from the first read to the second eliminated every correct
original final answer.

## What changed in practice

The [registered comparison](../E2-SLOT-LEARNING.md) pairs the same
24,648-parameter controller initialization, examples, order and update
budget in each seed. Both arms trained on actions for AA, AB and BB.
The treatment also taught which of two instruction positions to read.
Its weight started at 0.25, declined linearly after 3,072 updates and
reached zero at 9,216. The final 3,072 updates used action loss alone.
**No instruction position, intermediate key or answer was supplied at evaluation.**
The starting key and requested program were ordinary inputs.

Each controller used its own [frozen field reader](../E2-READERS/README.md)
at 49,152 updates. Those readers have 30,451,712 parameters apiece.
They practiced single reads and choosing a field. The small controller
learned the two-call procedure. It received the reader's actual first
answer as the next key. The reader weights stayed fixed.

## Retained complete paths

Each panel has 48 tables with 12 starting keys per program. Familiar
groups start from AA, AB or BB (1,728 groups). The withheld order BA
means B first, then A (576 groups). A strict success requires the right
operations, input keys, sources, responses and stops in **all six views**.
The [generator](../../../../sss/suites/ascii_school/learned/curriculum.py)
changes the starting key or either operation to require a new answer.
It separately reorders records and constructs a different first route
to the same intermediate key. Those two edits preserve the answer.
A familiar group can include BA as an edit.

Control and taught count the intersection at 9,216 and 12,288. Gain
is taught minus [action-only](../E2-ONLINE/FINDINGS.md) in groups.
Supplied is a [fixed loop](../E2-SUPPLIED/FINDINGS.md) measured once.
It supplies the operations and uses the emitted key. It has no retention
interval. Equal counts alone cannot establish identical group membership.

| Seed | Panel | BA control | BA taught | BA gain | BA supplied | Familiar control | Familiar taught | Familiar gain | Familiar supplied |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 7612 | validation | 0 | 572 | 572 | 572 | 569 | 1710 | 1141 | 1710 |
| 7612 | fresh | 0 | 571 | 571 | 571 | 570 | 1711 | 1141 | 1711 |
| 7613 | validation | 0 | 576 | 576 | 576 | 576 | 1728 | 1152 | 1728 |
| 7613 | fresh | 0 | 576 | 576 | 576 | 576 | 1728 | 1152 | 1728 |
| 7614 | validation | 0 | 576 | 576 | 576 | 576 | 1728 | 1152 | 1728 |
| 7614 | fresh | 0 | 576 | 576 | 576 | 576 | 1728 | 1152 | 1728 |

## Endpoints and paths on original questions

Final requires the right last value and stop at the right time. Path
also checks how the controller reached it. The [grader](../../../../sss/suites/ascii_school/learned/grading.py)
counts a lucky endpoint separately. Shifted final scores the original
target after increasing the emitted key by one modulo twelve before the
second call. This intervention tests whether the output depends on that
key. The same denominators apply to each row.

| Seed | Panel | Step | BA final | BA path | BA shifted final | Familiar final | Familiar path | Familiar shifted final |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 7612 | validation | 9216 | 576 | 576 | 0 | 1724 | 1724 | 0 |
| 7612 | validation | 12288 | 576 | 576 | 0 | 1724 | 1724 | 0 |
| 7612 | fresh | 9216 | 576 | 576 | 0 | 1724 | 1724 | 0 |
| 7612 | fresh | 12288 | 576 | 576 | 0 | 1724 | 1724 | 0 |
| 7613 | validation | 9216 | 576 | 576 | 0 | 1728 | 1728 | 0 |
| 7613 | validation | 12288 | 576 | 576 | 0 | 1728 | 1728 | 0 |
| 7613 | fresh | 9216 | 576 | 576 | 0 | 1728 | 1728 | 0 |
| 7613 | fresh | 12288 | 576 | 576 | 0 | 1728 | 1728 | 0 |
| 7614 | validation | 9216 | 576 | 576 | 0 | 1728 | 1728 | 0 |
| 7614 | validation | 12288 | 576 | 576 | 0 | 1728 | 1728 | 0 |
| 7614 | fresh | 9216 | 576 | 576 | 0 | 1728 | 1728 | 0 |
| 7614 | fresh | 12288 | 576 | 576 | 0 | 1728 | 1728 | 0 |

## Stability by program

Each triple gives kept / lost / gained strict groups, out of 576 per
program. The last two columns are retained strict counts under the
key shift. Shifting the key can itself break the path criterion.
The shifted **final** counts above test downstream use independently
of that grading rule.

| Seed | Panel | AA | AB | BA | BB | Shifted BA kept | Shifted familiar kept |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| 7612 | validation | 569/0/0 | 569/0/0 | 572/0/0 | 572/0/0 | 0 | 0 |
| 7612 | fresh | 570/0/0 | 570/0/0 | 571/0/0 | 571/0/0 | 0 | 0 |
| 7613 | validation | 576/0/0 | 576/0/0 | 576/0/0 | 576/0/0 | 0 | 0 |
| 7613 | fresh | 576/0/0 | 576/0/0 | 576/0/0 | 576/0/0 | 0 | 0 |
| 7614 | validation | 576/0/0 | 576/0/0 | 576/0/0 | 576/0/0 | 0 | 0 |
| 7614 | fresh | 576/0/0 | 576/0/0 | 576/0/0 | 576/0/0 | 0 | 0 |

The strict counts were stable through the final 3,072 updates without
position teaching. Reader 7612 still missed four validation and five
fresh BA groups despite getting every BA original right. The familiar
originals were already strong under action-only training. The large
familiar strict gain includes cases whose edits ask for BA.

The result supports a way to teach ordered selection for **two
instructions**. The action-only system [ran AB for BA](../E2-POLICIES/FINDINGS.md).
The [earlier intervention](../E2-POSITION-REPLAY/README.md) supplied
both positions at evaluation. Here the trained controller chose for
itself. These results do not isolate a unique mechanism or establish
transfer to longer programs, other readers or new instruction sets.
There are three paired training histories. Both panels are reused
development tables, and groups share tables and edits. The blind
panel remained closed.

## What the online check cost

Each allocation repeated 4,608 primitive calls to verify the reader
census, then ran both checkpoints with unchanged and shifted keys.
The [live runner](../../../../sss_integration/learned/slot_live.py)
matched each decision, response, stop and group to replay using the
census. It also checked the unchanged runs against the original
controller assessments and attention counts. Cached lookups do not
add device calls. Timings are seconds on Tesla P4. Evaluation includes
the census, live execution, cached replay and checks. Setup is separate.

| Seed | Panel | Calls | Setup | Census | Live | Cached | Evaluation |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| 7612 | validation | 115200 | 5.04 | 23.66 | 508.78 | 2.83 | 535.67 |
| 7612 | fresh | 115200 | 4.95 | 23.44 | 509.13 | 3.32 | 536.41 |
| 7613 | validation | 115200 | 5.03 | 23.51 | 509.24 | 2.81 | 535.95 |
| 7613 | fresh | 115200 | 5.04 | 23.52 | 509.34 | 2.80 | 536.06 |
| 7614 | validation | 115200 | 6.47 | 23.73 | 509.26 | 2.88 | 536.26 |
| 7614 | fresh | 115200 | 5.40 | 23.76 | 509.30 | 2.87 | 536.32 |

The six allocations totaled **691,200 reader calls**, including
27,648 census calls. Evaluation took 3,216.68 seconds in aggregate,
including 141.63 seconds for the census, 3,055.04 for live passes
and 17.49 for their cached counterparts. Setup took another 31.92
seconds. These sums exclude training and earlier control runs. They
measure verification work. Serving latency remains unmeasured.

The two 7612 runs began earlier than planned because the shell
wrapper executed the commands during a syntax check. They ran
serially with the registered inputs, locks and resource checks.
Both passed the same verification as the other seeds. No competing
allocation had started. We kept both runs and corrected the syntax
check before the next seed.

## Reproduce

Use the [training identities](../slot-pairs.json), [online protocol](../E2-SLOT-ONLINE.md)
and [verification steps](../E2-SLOT-VERIFY.md). The live execution
used the source manifest of `235c8a8`. The [ledger audit](../../../../tools/residual/learned/slot_live_report.py)
at `c5e7f5c` checked all six allocations and matched the reference
readers, controllers, bank and run identities. Regenerating traces
requires the original private inputs and a guarded device allocation.

The [public checker](../../../../tools/residual/learned/slot_live_tables.py)
recomputes all four tables from [scores.json](scores.json), including
the reference comparisons and turnover identities. Run from the
repository root with the standard library.

```sh
python -BS -m unittest sss_tests.test_live_slot_report sss_tests.test_live_slot_tables
python -BS -m tools.residual.learned.slot_live_tables
```
