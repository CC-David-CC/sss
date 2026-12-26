# The learned read works on new tables and as a step in a program

**All six readers trained with varying practice solved 96/96 new
families and every tested eight-call path.** Both fixed replays
scored zero complete families and zero complete paths. This confirms
transfer to new content and reuse under external control for seed
7310. Software chose the sequence of calls. Learning which operations
to compose remains open.

[Locked comparison and commands](TRANSFER.md) ·
[Eight training curves and endpoint identities](JOINT.md) ·
[Fresh generator 7a961b2](../../../../sss/suites/ascii_school/structured_rebinding_transfer.py) ·
[Program and independent scan](../../../../sss/suites/ascii_school/reader_chain.py) ·
[Execution da21ad0](../../../../sss_integration/structured_rebinding_transfer.py) ·
[Measurements](transfer1.json) ·
[Audit 4ee80fc](../../../../tools/residual/structured_rebinding_transfer.py) ·
[Tests](../../../../sss_tests/test_structured_rebinding_transfer.py)

## Fresh content

Freeze the 30,451,712-weight packet readers at update 344,064.
In each history, the last 49,152 updates varied record positions,
value codes, both or neither. Test 96 new tables and their seven
edits without giving the learner a location or answer. Require
exact generation through stop on all eight versions per family.
No assessment outcomes entered practice.

| History | Practice | Original | Strict by stage | Native top by stage | Auxiliary strict | Correct / wrong forced row |
|---|---|---:|---|---|---:|---:|
| Taught | Fixed | 8 | 0, 0, 0, 0 | 5, 2, 4, 4 | 96 | 21 / 5 |
| Taught | Order | 96 | 0, 0, 25, 96 | 2, 96, 96, 96 | 96 | 96 / 4 |
| Taught | Values | 96 | 0, 1, 8, 96 | 15, 96, 96, 96 | 96 | 92 / 4 |
| Taught | Joint | 96 | 0, 1, 24, 96 | 10, 96, 96, 96 | 96 | 96 / 7 |
| Full | Fixed | 4 | 0, 0, 0, 0 | 3, 4, 1, 6 | 0 | 12 / 2 |
| Full | Order | 96 | 0, 21, 96, 96 | 24, 96, 96, 96 | 0 | 73 / 4 |
| Full | Values | 96 | 0, 95, 96, 96 | 96, 96, 96, 96 | 0 | 86 / 4 |
| Full | Joint | 96 | 52, 96, 96, 96 | 96, 96, 96, 96 | 0 | 86 / 7 |

All denominators are 96. Native top and forced rows use original
requests. Auxiliary strict requires location on every view. Full is
answer-only full tuning after 768 taught updates with an optimizer
reset. The two histories are paired within the same initialization.
Every endpoint ended at 768/768 original practice fit.

The primary order intervention gained 96 strict families with no
losses in each history. Values and joint showed the same change.
The paired limits were [96, 96] for all six contrasts because every
family changed in the same direction. The intervals say nothing
about between-seed or execution-stack uncertainty. All eight
endpoints passed the registered software and negative controls.
The six successful readers got both sides correct with 96 flips
per key, relation and needed-fact change, and zero flips for order,
IDs, irrelevant evidence or alternate path. Taught and full fixed
got only 64 and 63 of 768 calls right despite using all 12 answers.

The trained location head solved every family for the taught fixed
reader even though it solved none freely. Conversely, full order
solved every family freely with zero complete auxiliary locations.
Forcing even the correct row through all blocks cost 23 correct
original answers there. Top location alone does not identify the
computation that produced the answer.

## Reusing a predicted value as the next key

The program alternates between two tables. For each valid generated
payload and stop it subtracts the payload offset to obtain the next
key. An invalid answer breaks the path. Each of two blocks contains
24 pairs of tables, both starting directions and 12 keys. Each of
the 576 groups requires five correct paths through every step.
The five views are the original, a new key, a changed relation,
a row permutation and an alternative input yielding the same result.

| Practice | Strict paths per block at depths 1, 2, 3, 4, 8 | Mean final symbol margin, block 1 / 2 | Malformed calls, block 1 / 2 |
|---|---|---|---|
| Taught fixed | 0 at every depth | −21.79 / −21.72 | 0 / 2 |
| Taught order | 576 at every depth | 48.12 / 48.13 | 0 / 0 |
| Taught values | 576 at every depth | 53.57 / 53.71 | 0 / 0 |
| Taught joint | 576 at every depth | 52.37 / 52.66 | 0 / 0 |
| Full fixed | 0 at every depth | −22.90 / −22.53 | 9 / 0 |
| Full order | 576 at every depth | 18.08 / 18.08 | 0 / 0 |
| Full values | 576 at every depth | 20.10 / 20.12 | 0 / 0 |
| Full joint | 576 at every depth | 18.25 / 18.25 | 0 / 0 |

Margins compare the correct symbol to its strongest competitor over
2,304 distinct requests per block. Each varied reader generated the
right symbol and stop for every request. At depth eight, reversing
the starting table changed 238/288 targets in block one and 237/288
in block two. These readers flipped exactly those answers and kept
the other 50 and 51 correct. Fixed replay sometimes ended correctly
after an earlier error on the unedited path (49 and 54 times for
taught, 51 and 50 for full). Neither replay solved any complete
five-view group even when checking only the final answer at eight.

At depth eight, shifting, deranging or fixing the last input key
gave zero strict groups for every reader. Supplying the true key
or extracting upstream payloads from native top rows gave 576 in
both blocks for each varied reader. Extraction via the auxiliary
head gave 576 for taught varied readers and zero for full varied
readers. These extraction controls bypass upstream generation.
The free paths above use the actual generated symbols.

## Cost and scope

The one-GPU FP32 assessment used PyTorch 2.14.0+cu132, batch eight.
Elapsed time per reader was 32.26–32.51 s, including 5.93–6.03 s
to load and verify, 2.49–2.55 s to prepare inputs and 17.39–17.67 s
for the single-read assessment. Peak allocated memory was
552,846,848 bytes. Exhaustive inference took 3.22–3.27 s in block
one and 2.19–2.24 s in block two. Composition across depths took
0.34–0.38 s per block. Each depth-eight block reuses cached outputs
for 23,040 logical calls. This timing cannot estimate the latency
of eight sequential neural calls. Paths also reuse the same tables,
so they do not provide thousands of independent replicates.

The experiment isolates a change in practice within each history
on one execution stack. It leaves cross-stack reproducibility,
new seeds, an ordinary learner comparison and learned program
selection unresolved. All eight endpoints completed. Two local
audits agreed on the aggregate. To check the saved result, run

```sh
D=docs/residual/structured-teaching/rebinding
python -BS -m tools.residual.structured_rebinding_transfer "$D/forks8.json" "$D/transfer1.json"
python -BS -m unittest sss_tests.test_structured_rebinding_transfer sss_tests.test_reader_chain
python -B -m unittest sss_integration.test_structured_rebinding_transfer sss_integration.test_reader_chain
```
