# Does the model follow the requested key?

[Key changes](keys.csv) · [Diagnostic scores](diagnostics.csv) · [Round metrics](rounds.csv) · [Per-skill results](skills.csv) · [All experiments](../README.md)

We held a six-row table fixed and asked for each of its six keys in turn. Each value begins with a distinct character. If the first prediction stays the same across all six questions, at most one can be right.

After 32 extra rounds starting at round 64, repeatedly practicing the same table with different questions had little effect on this failure. In 255 of 288 checks the first prediction stayed the same. Training with new distractors gave 260 of 288. Neither approach ever got all six initial characters right.

| Measure at round 96 unless specified | Repeated tables | New distractors |
| --- | ---: | ---: |
| Whole curriculum of 675, three seeds | 353 / 354 / 340 | 337 / 347 / 341 |
| Frozen lookups of 32, three seeds | 0 / 0 / 0 | 0 / 0 / 0 |
| Fresh lookups, rounds 89–96 | 0 / 192 | 1 / 192 |
| Two rows, one character, exact | 84 / 288 | 53 / 288 |
| Six rows, six characters, exact | 0 / 288 | 0 / 288 |
| First character unchanged across all keys | 255 / 288 | 260 / 288 |

The diagnostic reuses 48 tables with and without a tool declaration across three seeds. The 288 checks are correlated. The two-row results use a separate diagnostic with balanced target positions. Exact requires the complete answer and its terminator. No tool ran. The higher overall scores in two seeds do not demonstrate successful retrieval. Further training, representation and induction of the requested key remain open questions.

Each arm replaces 96 lookup examples per round. Keys, target positions, answers, sequence lengths and other lessons are matched. The independent arm regenerates distractors. SSS checks the original seed histories through round 64, the changed lesson hashes, matching fresh panels, token budgets, diagnostic coverage and checkpoint identity.

## Reproduce

Follow the table practice commands in the [learning study](../../ASCII-CEILING.md). UNIFORM contains the original balanced runs. TABLES contains reuse and independent subdirectories with the same three seed numbers. The second table root can point to a separate location for the third seed. OUT is a new report directory.

```sh
python3 -m sss.suites.ascii_school.table_report "$UNIFORM" "$TABLES" "$TABLES" "$OUT" --end 96
```
