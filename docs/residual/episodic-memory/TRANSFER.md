# Familiar questions transfer to new histories. New combinations still fail.

At **100,000 world-question pairs**, all six readers executed the entire required path, gave the right answer and stopped on **128 of 128** fresh-history requests. All six scored **0 of 32** on new combinations. None got even a final answer right on those 32 in free interaction. This is a single-seed synthetic development result. The 128 exact scores test applying familiar procedures to new records.

[Protocol](README.md) · [First 10,000](FIRST.md) · [102 readings](through100k.csv) · [Render figure](../../../tools/residual/memory_plot.py) · [Question overlap](../../../tools/residual/memory_coverage.py)

![Six learning curves and a breakdown of correct first calls, full call sequences and answers given reference observations](through100k.svg)

## What was new?

I compared each tokenized question, including the schema header and numbers, against the 100,000 practice questions. All 128 fresh-history questions occurred verbatim in practice. Each of the 32 new combinations used only tokens that had already appeared in practice questions, arranged into previously unseen instructions. In contrast, every reworded question contained at least one token absent from practice questions. The vocabulary can encode all of them.

| Development panel | Requests | Exact question previously seen | All question tokens previously seen | Distinct new question tokens | Required reads 0 / 1 / 2 |
|---|---:|---:|---:|---:|---|
| Fresh histories | 128 | 128 | 128 | 0 | 8 / 112 / 8 |
| Reworded | 128 | 0 | 0 | 37 | 8 / 111 / 9 |
| Renamed schema | 128 | 0 | 0 | 7 | 8 / 107 / 13 |
| New combinations | 32 | 0 | 32 | 0 | 0 / 3 / 29 |
| Combined | 32 | 0 | 0 | 14 | 0 / 4 / 28 |

The deterministic policy replayed every request successfully through all three command formats. I also compared this generator-based count against the questions in the private compact training stream. The counts agreed. The eight histories differ across panels. Wording changes introduce lexical differences, and the new combinations ask for two reads more often. No single cause follows from this comparison.

## What did the readers learn to use?

The first two columns give **exact, unassisted** path counts on fresh histories. The next two use the same 128-request denominator with rewording and schema aliases. Hidden scores exact predictions along a reference prefix with observations masked. It retains reference actions and can leak information through them. The last column counts trios that passed the original request, a changed relevant setting and a distractor edit. These edits concern one task only.

| Reader | Commands | 10k | 100k | Reworded | Aliases | Hidden | Edited trios / 8 |
|---|---|---:|---:|---:|---:|---:|---:|
| Packet | Compact | 82 | 128 | 0 | 29 | 9 | 8 |
| Sequence | Compact | 99 | 128 | 0 | 36 | 8 | 8 |
| Packet | SQL | 95 | 128 | 0 | 8 | 20 | 8 |
| Sequence | SQL | 68 | 128 | 0 | 2 | 16 | 8 |
| Packet | JSON | 66 | 128 | 2 | 22 | 27 | 8 |
| Sequence | JSON | 43 | 128 | 0 | 24 | 23 | 8 |

All six rose from zero to eight successful trios. This supports useful dependence on the returned value in this setting. The same checks leave general query planning open. In particular the SQL packet reader got 128 of 128 answers when given the reference sequence on renamed schemas, but only 8 full paths. It also scored eight on the reference prefixes, where only the eight direct answers passed. It predicted zero of the 120 required first queries correctly.

## Where does a new combination fail?

Each column below uses the same 32 requests. First call and all calls require every corresponding greedy token on the reference prefix. Given results scores only the final answer and stop after supplying the verified commands and observations. It can reward copying. The last two columns use free execution. Invalid counts episodes with at least one error. Early counts answers before the required number of reads. They can overlap.

| Reader | Commands | First call | All calls | Given results | Invalid | Early |
|---|---|---:|---:|---:|---:|---:|
| Packet | Compact | 8 | 0 | 9 | 8 | 10 |
| Sequence | Compact | 14 | 0 | 27 | 4 | 8 |
| Packet | SQL | 8 | 0 | 3 | 5 | 7 |
| Sequence | SQL | 8 | 0 | 27 | 21 | 15 |
| Packet | JSON | 8 | 0 | 7 | 8 | 10 |
| Sequence | JSON | 8 | 0 | 12 | 22 | 1 |

A correct first call followed by zero complete call sequences means every first-call success required another call and failed it. With compact commands the sequential reader started 14 queries correctly. It could answer 27 given the reference path. It finished zero by itself. Supplying only the first observation, varying just the second operation on the same history, and testing against an incorrect observation are useful next checks. No claim of an architecture advantage or of delayed generalization follows from this seed.

## Audit and reproduction

Model seed 7701, world seed 1701, 6,250 histories, 12,500 updates. Every 10k checkpoint was resumed with model, optimizer, random states and ordering intact. All six 100k checkpoints passed readback, size and archive checksum checks. The sequential JSON run started in a later resource window. All post-10k runs use [53072f0](https://github.com/CC-David-CC/sss/commit/53072f01af9b769b39aceff1794263b6c16010b4). The change in when previous gradients are released is described in [the first report](FIRST.md). The measurements retain regressions. The first perfect fresh-history score occurred at different updates and sometimes fell again. Both training and continued assessment use the original fixed points.

The CSV contains 17 readings per run. Prefix diagnostics use exact paths. Practice covers the first eight training histories. The fields starting with `ops_` cover new combinations. Live columns and the final four fields record unassisted interactions at the two milestones. Empty cells mean unmeasured. Tokens exclude padding, labels count supervised tokens and positions include model input padding. Training seconds are cumulative as measured by the adapter and exclude the probes. The first update of a restarted process can include initialization overhead. These readings match examples across formats and do not match token budgets.

Follow [the run commands](README.md#local-reproduction) with each reader and format. The coverage check regenerates practice questions and verifies the independent reference against SQLite. It needs no training data files.

```sh
python -BS -m unittest sss_tests.test_memory_coverage sss_tests.test_episodic_memory
python -BS -m tools.residual.memory_coverage --examples 100000
python -BS -m tools.residual.memory_plot docs/residual/episodic-memory/through100k.csv > "$OUT/through100k.svg"
```
