# Does the first read choose what happens next?

[Study question](../study-30m/README.md) · [Earlier order tests](E3-independent/README.md)

In the earlier two-step task, a controller could forward a key and still decide the second instruction in advance. This development task makes the choice depend on the key that comes back. The earlier banks, scores, frozen Level 0 and sealed assessment stay separate.

## A request

The first reader gets a table, a starting key and instruction A or B. It must emit a key from 0 through 11 and stop. The selector sees only that returned key and a rule displayed as two rows. Each row gives six keys and an instruction, C or D. The selector chooses a single instruction. The second read uses the actual returned key on a different table. It must emit a final symbol from 14 through 25 and stop.

For example, if the returned key moves from the C set to the D set, both the required instruction and the answer must change. A move to a different key in the **same** set still changes the answer, while the instruction must stay the same. The generator checks that an answer collision cannot make these two cases ambiguous.

An invalid stopped pair or decision ends the attempt. An incorrect but valid key continues down the selected path. The evaluator checks the key, required instruction, consistency with the observed key, final answer, entire path and number of reads separately. A lucky right answer after a wrong key fails the path test. Reader exceptions remain visible as software failures.

## Eight views of one request

| View | Intervention | Relative to the base request |
|---|---|---|
| Base | No change | Both reads and stops required |
| Switch | Change the first result to a key across the boundary | Different instruction and answer |
| Stay | Change it to another key on the same side | Same instruction, different answer |
| Reverse | Exchange which instruction belongs to each set | Same key, different instruction and answer |
| Display | Exchange the display positions of both rows | Same key, instruction and answer |
| Order | Reorder the rows in both tables | Same key, instruction and answer |
| Rename | Rotate all IDs, key symbols, memberships and final symbols by one | Equivalent after inverting the rotation |
| Source | Change the first instruction and start so the intermediate key stays fixed | Same key, second instruction and answer |

Switch and stay edit the fact read by the query. To preserve a bijective codebook, the generator exchanges its payload with a second destination's payload throughout the table. This changes four encoded rows, one per affected destination and relation. Every edge, row position, rule, starting key and second table stays fixed. The two relations are permutations. Cross-set partners are matched one to one with different final answers under either assignment of C and D.

## What the controls found

**Equal answer totals can conceal different behavior on the same edits.** On the fresh development panel, the rule-only and shifted-key controls each gave 1,536 right answers. Only the latter got both sides of any switch right. In every control here, the reader itself was an exact lookup. These counts measure the diagnostic, with no model training or inference.

| Selector | Right answers / 3,072 | Both base and switch / 384 | Both base and stay / 384 | All eight paths / 384 |
|---|---:|---:|---:|---:|
| Supplied rule and key | 3,072 | 384 | 384 | 384 |
| Always C | 1,536 | 0 | 192 | 0 |
| First displayed row, key hidden | 1,536 | 0 | 192 | 0 |
| Opposite instruction | 0 | 0 | 0 | 0 |
| Visible key shifted by one | 1,536 | 112 | 72 | 40 |
| Random per call | 1,509 | 90 | 81 | 0 |

The second reader still receives the **actual** key in every row. Shifting only the selector input can leave the shifted key in the correct set, which accounts for some complete successes. A deterministic selector that sees only the unchanged rule must choose the same instruction for both sides of a switch. This makes passing that pair impossible. A random selector can get both sides right by chance.

The generator uses 16 practice episodes, four validation episodes and four fresh development episodes. Each contains two tables and a membership partition. Topologies are distinct across these episodes, including after arbitrary renaming that preserves the relations. Membership assignments are held apart under cyclic ID changes, exchanging sets and reversing their display. This tests new assignments within a twelve-key vocabulary. It cannot establish transfer to new key counts or arbitrary programs.

One episode has 96 ordered anchors, from 12 starts, two first instructions, both rule assignments and both display orders. Each anchor has eight views. Some views recur as another anchor, including display, reverse and source. Count all eight correct paths for strict success and use the same anchors for comparisons over time. The fresh panel has only **four** distinct episode and partition pairs. Use whole episodes and training seeds for uncertainty. View totals are correlated. The software controls each made 6,144 fresh symbolic reads. These counts do not estimate live model cost.

## Reproduce locally

Run from the repository root. The tests include an independent lookup by row, denial of just the selector key, a deliberately wrong first result with a lucky final answer, and invalid outputs at either step. The report emits aggregate JSON with no examples or model files.

```sh
python3 -BS -m unittest -v sss_tests.test_key_choice
python3 -BS -m tools.residual.learned.key_choice
```

[Generator and executor](../../../sss/suites/ascii_school/learned/key_choice.py) · [Tests](../../../sss_tests/test_key_choice.py) · [Control report](../../../tools/residual/learned/key_choice.py)

A learned test should vary help during practice and score complete paths after withdrawal. Its selector must use the returned value. A score from a symbolic read, a replay of a recorded output and a live neural call each require a separate label.
