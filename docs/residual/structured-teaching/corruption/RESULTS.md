# The evidence seen during practice matters

In the first matched four-way comparison, only the reader trained on the original tables solved complete groups. The same trained reader still succeeded when we changed row order **at evaluation**. Changing row order **during training** produced a different outcome. That model found every requested row and failed every whole group on the new panel. These are seed 7311 results at a fixed budget, with both initial weights and training order held constant across GPU arms.

[Protocol](PROTOCOL.md) · [All 348 comparisons](lookup.csv) · [Local audit](../../../../tools/residual/corruption_results.py) · [Tests](../../../../sss_tests/test_packet_number_results.py)

## How long did it take?

For the clean GPU run, the first measured success on the 24-record development task was **42/48 at 6,144**. All readings through 3,072 were zero. The first perfect reading here was **9,216**, repeated at 12,288. The [earlier study](../delayed/UPDATE-7311.md) used a different execution. Keep its first observed milestones separate.

On 96 additional groups at 12,288, each success requires the entire generated answer including stop on all eight versions. The control columns change what each trained reader sees at evaluation. The location column measures the auxiliary head on the same clean inputs. The final column counts distinct generated sequences on those inputs.

| Training | Clean | Reordered | Blind | Shuffled | Located | Distinct |
|---|---:|---:|---:|---:|---:|---:|
| Clean | 96 | 96 | 0 | 0 | 96 | 12 |
| Blind | 0 | 0 | 0 | 0 | 0 | 1 |
| Shuffled | 0 | 0 | 0 | 0 | 0 | 11 |
| Reordered | 0 | 0 | 0 | 0 | 96 | 11 |

Each of the three alternative training conditions also scored zero full groups on the clean 24-record task at every development reading. The blind reader gave a constant output on all 768 new inputs. The shuffled reader produced 11 different sequences with zero complete successes. Variation alone cannot establish useful dependence. Independent CPU runs of the blind and shuffled treatments also scored zero fresh groups and produced 1 and 12 distinct sequences respectively. CPU and GPU runs use separate numerical paths.

## Does a smaller input help?

The clean reader ended with 48/48 on the 24-record development groups, 19/48 on the four-record selection task and 0/48 on the one-record copy task. It located all 48 in each case. The smaller tasks also change input format and which edits apply. This is a transfer failure. The comparison cannot isolate table size alone.

The 30,451,712-parameter models practiced 768 repeated graphs through 12,288 updates. The test measures lookup, independent of [the text and numerical lessons](../../transfer/RESULTS.md). The new graph panel excludes both earlier confirmation panels. This first comparison gives no estimate of the probability of eventual success. The [complete comparison of initialization and order](CROSS.md) adds all four matched runs and two further packet seeds.

## Local checks

Use the [runner](PROTOCOL.md) and keep each console log next to its output folder with the same name plus `.log`. The local audit expects `$ROOT/out/records-packet-7311-7311-$arm` and `$ROOT/out/records-cpu-7311-$arm`. It checks the logged step and endpoint summaries against the result files, all saved checkpoint digests, the shared initialization and order, and the new panel fingerprint. Only counts are exported.

```sh
python -BS -m tools.residual.corruption_results --source "$ROOT" --dest "$ROOT/lookup.csv"
python -BS -m tools.residual.corruption_results
python -BS -m unittest sss_tests.test_packet_number_results
```
