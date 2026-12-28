# Did the reader keep using the second instruction?

**On 16 of the same 44 tables, one reader went from repeating B to following B then A, then back to repeating B.** This happened in the staged run with seed 7612. The other two staged runs never passed the same three-table B then A check. These counts describe how the readers answered. They do not identify an internal circuit.

The task asks the reader to apply B, then apply A to the value it just found. Practice includes AA, AB and BB. Every practiced two-step instruction starting with B ends with B. The [first replay](E1-ANCHOR.md) found that many errors matched BB. Comparing checkpoints on the **same examples** lets us tell a change in behavior from a change in the mix of questions.

## Follow one table through training

Take a source table where BA and BB give different answers. Keep the starting key and both possible first reads fixed. In one copy, change the BA answer and keep BB fixed. In another copy, change BB and keep BA fixed. Give the model the same BA instruction each time.

For a BA pass, the reader must give the BA answer and stop correctly on the original and both copies. A BB match requires the BB answer and stop on all three. The remaining cases include invalid stops, inconsistent behavior and answers matching neither rule. The two edits share the original. They are one test per source table.

| Staged 7612 updates | BA on all three | BB on all three | Other | Sources |
| ---: | ---: | ---: | ---: | ---: |
| 36,864 | 1 | 36 | 7 | 44 |
| 49,152 | 21 | 17 | 6 | 44 |
| 61,440 | 0 | 42 | 2 | 44 |
| 73,728 | 0 | 44 | 0 | 44 |

Of the 21 BA passes at 49,152, **20 matched BB at 61,440**. One moved to Other. Sixteen of the 20 that switched to BB had also matched BB at 36,864. Another 12 sources matched BB at every checkpoint. A score at only 49,152 would hide the reversal. A score at only 73,728 would miss the temporary success.

Scoring each edit direction separately gives a useful cross-check. On the original plus the BA edit, 21 of 22 previously correct pairs switched to BB. On the original plus the BB edit, 22 of 22 switched. Neither direction retained a BA pass. The two sets of 22 correct pairs shared 21 sources.

## Compare all seeds and the direct schedule

Counts below are BA passes on the original and both edits for each alternative. Each cell follows the same sources over time. Staged runs have four checkpoints from 36,864 to 73,728. Direct runs have two, at 36,864 and 49,152. Consecutive checkpoints are 12,288 updates apart. All readers have 30,451,712 parameters.

| Seed | Schedule | BA vs AA, out of 40 | BA vs AB, out of 35 | BA vs BB, out of 44 |
| --- | --- | --- | --- | --- |
| 7612 | Staged | 0 → 17 → 0 → 0 | 0 → 14 → 0 → 0 | 1 → 21 → 0 → 0 |
| 7613 | Staged | 0 → 0 → 0 → 0 | 0 → 0 → 0 → 1 | 0 → 0 → 0 → 0 |
| 7614 | Staged | 0 → 0 → 0 → 0 | 0 → 0 → 0 → 0 | 0 → 0 → 0 → 0 |
| 7612 | Direct | 0 → 0 | 0 → 0 | 0 → 0 |
| 7613 | Direct | 0 → 0 | 0 → 0 | 0 → 0 |
| 7614 | Direct | 0 → 1 | 0 → 0 | 0 → 0 |

At 73,728, staged 7613 and 7614 matched BB on just 1 and 3 of the 44 sources respectively. Low BA scores by themselves tell us little about the mistake. For example, 7614 matched AB on 12 of the 35 sources in that separate comparison. An Other outcome in one comparison does not imply that the reader was insensitive to every input.

The [registered edit design](PLAN.md) begins with 48 source tables. It rejects changes that violate the graph constraints or fail to distinguish the two rules. The AA and AB directions retained 44 and 39 sources per direction, respectively. Their intersections contain 40 and 35. The BB directions each retained the same 44. Different alternatives can share source tables, so keep denominators separate. This trajectory analysis is exploratory. It adds no training, checkpoint selection or new evaluation split. All results are on development tables.

## Check the counts locally

The [aggregate CSV](e1-changes.csv) contains every observed path with its multiplicity. Each update column is BA, the named alternative, or `other`. Empty cells indicate that direct training ended. The `changes` column names the rule whose answer moves. Use `both` for the intersection above. For example, selecting staged 7612, alternative BB, changes both and the path BB, BA, BB, BB returns 16 sources. Do not add the single-direction and intersection rows.

Run the checks from the repository root. They verify the public table, both types of positive control, invalid stops, repeated sources, coverage and the reported transitions. They need neither a GPU nor training data.

```sh
python -BS -m unittest sss_tests.test_learned_edit_changes
```

Rebuilding from actual outputs requires the 18 sealed E1 replay directories. Set `REPLAYS` to their parent directory. This read-only comparison rebuilds the 254 edit pairs, verifies the ordered receipts against the [parent register](parents.json), scores 9,144 responses including repeated originals and checks the CSV byte for byte. Aggregate counts alone cannot reconstruct the underlying answers.

```sh
python -BS -m tools.residual.learned_edit_changes "$REPLAYS" --check docs/residual/learned-composition/e1-changes.csv
```
