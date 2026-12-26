# Initial weights and the order of practice both mattered

**Changing only the order of the same examples took one 30M packet reader from 95/96 to 0/96 and another from 0/96 to 96/96.** Both unsuccessful readers still located the requested record on at least 92 of 96 complete groups. This is an interaction within a two-by-two experiment. Equal seed numbers have no established advantage.

[Locked design](PROTOCOL.md) · [190 measurements](cross.csv) · [Earlier subset and independent CPU checks](RESULTS.md) · [Loader comparison](../EXECUTION.md) · [Exporter](../../../../tools/residual/packet_replication.py) · [Tests](../../../../sss_tests/test_packet_replication.py)

## Change the order of examples

The 30,451,712-weight packet model practiced the same 768 original graphs, eight examples per update, for 128 shuffled passes. Each of the four cells held the optimizer recipe, labels, table contents, assessment groups, execution stack and 12,288-update budget fixed. A group requires the exact generated answer and stop on the original request and all seven edits. The first three scores are out of 48 on the recurring development panel. The remaining scores are out of 96 on an additional panel evaluated at the end. Location measures the auxiliary head separately.

| Weight seed | Order seed | 6,144 | 9,216 | 12,288 | Fresh located | Fresh solved | Fresh solved with rows reordered |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 7310 | 7310 | 30 | 43 | 47 | 96 | 95 | 96 |
| 7310 | 7311 | 0 | 0 | 0 | 92 | 0 | 0 |
| 7311 | 7310 | 0 | 0 | 0 | 96 | 0 | 0 |
| 7311 | 7311 | 42 | 48 | 48 | 96 | 96 | 96 |

Every reading through 3,072 was zero. With weights 7311 and order 7310, the reader got 11 originals right, predicted 13 distinct sequences and located all 96 complete groups. It solved zero. A varied output and a perfect location score can coexist with failure on the required edits.

## Change the order of rows inside each example

In this separate comparison each seed fixes both initialization and example order. The columns change the **training** input. All entries score the same clean 96 groups at 12,288. A row permutation moves the teaching labels with the records. Shuffling replaces the evidence with another graph's table and keeps the original answer.

| Model and seed | Original | Reordered | Blind | Shuffled |
|---|---:|---:|---:|---:|
| Packet 7311 | 96 | 0 | 0 | 0 |
| Packet 7312 | 0 | 94 | 0 | 0 |
| Packet 7313 | 96 | 96 | 0 | 0 |
| Sequence 7311 | 0 | 0 | 0 | 0 |

At 7312, reordered training first passed 26/48 at 9,216 and reached 46/48 at 12,288. At 7313 the original training condition already passed 5/48 at 1,536 and 47 at 3,072, fell to 44 at 6,144, then passed all 48 twice. Both architectures with reordered training at 7311 located all 96 fresh groups and solved zero. One sequence seed offers little evidence about an overall architecture difference.

The 7311 original packet run is shared across the tables and counted once among 19 runs. All 19 scored zero on the blind and shifted-table assessments of the fresh panel. The [late change in practice](../rebinding/TRANSFER-RESULTS.md) asks a different question. It varies rows or codes after extensive practice on a single initialization. Its strong results motivate replication across histories and seeds.

## Why keep executions separate?

The [earlier 7310 continuation](../full-tuning/runs.jsonl) solved zero complete groups at each of the last three development readings shown above. The initial weights, question order, validation fingerprint and parameter count agree with the 7310/7310 row. The two-update replay checks already have different model digests (`3a32b398` and `1be71a98` across the two runs). Both passed their own replay checks. GPU generation, software builds, training harness and tensor construction differed. [CPU reconstruction](../EXECUTION.md) checked that the three loaders supplied the same values. The cause of divergence remains unresolved. No run establishes that a failed seed can never learn.

## Read the measurements

In [cross.csv](cross.csv), the six identifying columns specify model, weight seed, example order, training condition, update and panel. Each assessment condition reports original hits, complete locations, complete answers, their intersection and distinct generated sequences. The final two fields report complete one- and four-record successes on development only. Those fields are empty on the fresh panel.

Run the [training commands](PROTOCOL.md) for the grid in the [exporter](../../../../tools/residual/packet_replication.py). Keep each private run under `$ROOT/out/records-$model-$seed-$order-$arm` with its adjacent `.log`. The [paired row study](../../transfer/ROW-REPLICATION.md#reproduce-locally) describes the shared export. From the project root the following checks use only public measurements.

```sh
python -BS -m tools.residual.packet_replication
python -BS -m unittest sss_tests.test_packet_replication sss_tests.test_packet_number_results
```
