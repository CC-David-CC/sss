# A million examples taught familiar searches. The second call still failed.

**All six readers completed every familiar search at 100,000 examples. At one million examples, five scored 128/128 and one scored 127/128. Every reader still scored 0/32 on the new combinations.** The strongest answer score with the correct calls and results supplied was 30/32 for the sequential SQL reader. Left to choose its own actions, that reader returned one correct answer and completed zero correct paths.

[Protocol](README.md) · [Compact commands](COMPACT.md) · [SQL](SQL.md) · [JSON readings](json1m.csv) · [What practice covered](ROLES.md)

![Complete paths on five panels and the split between making calls and answering from supplied results, for six readers.](six1m.svg)

## What did extra practice change?

A command format specifies how to ask memory a question. A reader specifies how the model processes its input. Both readers tried all three formats. Each had 30,482,944 parameters and saw the same underlying examples in the same order.

The 10k, 100k and 1M columns count **complete paths under free generation** on 128 requests with familiar operations and fresh histories. These are the only three free checkpoints. The remaining columns use the correct preceding tokens. They show the first measured perfect score, the lowest score from 12,500 through 125,000 updates, and performance with observations hidden at the end.

| Commands | Reader | 10k | 100k | 1M | First 128 at update | Later low | Hidden |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Compact | Packet | 82 | 128 | 128 | 4,096 | 127 | 11 |
| Compact | Sequence | 99 | 128 | 128 | 3,072 | 104 | 8 |
| SQL | Packet | 95 | 128 | 128 | 8,192 | 127 | 13 |
| SQL | Sequence | 68 | 128 | 128 | 6,144 | 121 | 19 |
| JSON packet | Packet | 66 | 128 | 127 | 12,288 | 127 | 17 |
| JSON packet | Sequence | 43 | 128 | 128 | 8,192 | 127 | 12 |

The sequential compact reader reached a perfect score on correct prefixes at 3,072 updates. It dipped to 104 at 16,384 before returning to 128. Every reader fell below 128 on at least one later reading. A first success and a reliable skill are different measurements.

Hiding the results reduced familiar scores to 8–19. All six passed the eight current-port checks at the end, including an answer-changing edit and an irrelevant edit for each history. This is evidence that observations mattered on these tasks. The hidden control keeps the correct commands, which can still reveal structure.

Changes in phrasing and schema names remained difficult. At one million examples the best reworded score was 11/128 and the best renamed-schema score was 32/128, both for the packet reader using compact commands. Every reader scored zero on the 32 requests that changed wording, names and composition together.

## What failed on the 32 new combinations?

These are counts at 125,000 updates. Under the correct preceding tokens, **first call** covers one whole command, **all calls** covers every required command, and **given results** scores answer and stop after all verified observations. In free generation, **answer** credits the right answer even along another path. **Path** also requires the prescribed retrieval. Invalid counts requests with an invalid action. Early counts answers before the prescribed number of reads. They can overlap. Queries counts calls across all 32 requests.

| Commands | Reader | First call | All calls | Given results | Answer | Path | Invalid | Early | Queries |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Compact | Packet | 8 | 0 | 20 | 0 | 0 | 0 | 8 | 53 |
| Compact | Sequence | 16 | 0 | 25 | 1 | 0 | 1 | 5 | 56 |
| SQL | Packet | 8 | 0 | 15 | 0 | 0 | 9 | 6 | 55 |
| SQL | Sequence | 10 | 0 | 30 | 1 | 0 | 5 | 16 | 45 |
| JSON packet | Packet | 8 | 0 | 10 | 0 | 0 | 8 | 8 | 53 |
| JSON packet | Sequence | 8 | 0 | 11 | 0 | 0 | 16 | 15 | 44 |

Even at intermediate readings, the all-calls column stayed at zero across 26 checkpoints per reader. At the final reading every reader got at least eight first calls completely right. Each such success must have required a second command, since a successful single command would count under all calls. At least one token of each of those second commands was wrong even with a verified prefix. The aggregate scores cannot distinguish choosing the wrong operation from copying the wrong argument or making a formatting error.

The [practice audit](ROLES.md) found a common shortcut. **All 93,781 two-read lessons ended by fetching text.** All 29 two-read tests here need another operation at that position. The other three requests need only one read. The next [frozen-reader check](SECOND-CALL.md) moves the returned identifier and varies which field the question asks for. It will test whether readers preserve the link, change the operation, do both or do neither.

## The completed JSON comparison

![Paired JSON command curves for new histories, hidden results, all calls and answering with results.](json1m.svg)

The JSON packet reader first scored 128/128 on familiar prefixes at 12,288 updates. The sequential reader reached it at 8,192. Given the verified calls and results for the new combinations, the two readers moved from 7 and 12 correct answers at 100,000 examples to 10 and 11 at one million. Neither produced a correct final answer on those 32 requests during free generation at one million.

## Scope and cost

This comparison follows one model seed (7701) and one world stream (1701). Each of the six runs continued its own 10,000 and 100,000 example checkpoints. The 18 checkpoint receipts represent six trajectories. The panels reuse eight histories each, so neither nearby checkpoints nor individual questions are independent replications. Treat the cross-format ordering as descriptive. The same observations do not establish what another seed, curriculum or longer run could achieve.

| Commands | Input and output tokens | Supervised labels | Padded positions | Packet training seconds | Sequence training seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Compact | 32,674,617 | 10,259,230 | 41,600,088 | 830.0 | 823.6 |
| SQL | 44,424,741 | 22,009,354 | 56,261,312 | 822.8 | 820.4 |
| JSON packet | 56,894,266 | 34,478,879 | 87,369,136 | 819.5 | 815.1 |

Counts are per reader. Exposure matches within each pair. Command lengths and padded positions differ across formats. The reported training timers do not cover the full experiment.

## Reproduce the comparison locally

Use the three paired files [compact](compact1m.csv), [SQL](sql1m.csv) and [JSON](json1m.csv) together with the [100,000-example prefix](through100k.csv). The checks verify the published history, exposure and tables and regenerate the two charts. They need only Python and the repository.

```sh
python -BS -m tools.residual.memory_six --check
python -BS -m unittest sss_tests.test_memory_six sss_tests.test_memory_million
python -BS -m tools.residual.memory_million_plot docs/residual/episodic-memory/json1m.csv
```
