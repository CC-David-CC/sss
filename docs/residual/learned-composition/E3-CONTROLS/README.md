# Before learning four instructions, can the reader follow them?

[Study index](../README.md) · [Training protocol](../PLAN.md) · [Aggregate receipts and all 16 pairs](census.json) · [Control code](../../../../sss_integration/learned/bridge.py)

**With the operation order supplied, the system followed every two-step original in this check.** The runner asked the same frozen reader for its first key and sent that emitted key into its second request. A and B name the two relations in one table. C and D name the same two relations in a second, independent table. The two tables share twelve key symbols. Crossing from one table to the other worked on 862 of 864 six-view groups. Staying in one table also worked on 862 of 864.

These are bounded interface checks. We measured every single-call response across the census, then compared full two-call traces to newly executed requests on the **first episode only** in each split. Each row below uses 16 ordered pairs × 12 keys in that one episode. Each strict group requires the entire stopped path on the original and five edits. None of the steps used a gold intermediate key.

| Seed | Split | Episodes in single-call census | Originals /192 | Within table, strict /96 | Cross table, strict /96 | All strict /192 |
|---:|---|---:|---:|---:|---:|---:|
| 7612 | practice | 64 | 192 | 96 | 96 | 192 |
| 7612 | validation | 12 | 192 | 96 | 96 | 192 |
| 7612 | fresh | 12 | 192 | 94 | 94 | 188 |
| 7613 | practice | 64 | 192 | 96 | 96 | 192 |
| 7613 | validation | 12 | 192 | 96 | 96 | 192 |
| 7613 | fresh | 12 | 192 | 96 | 96 | 192 |
| 7614 | practice | 64 | 192 | 96 | 96 | 192 |
| 7614 | validation | 12 | 192 | 96 | 96 | 192 |
| 7614 | fresh | 12 | 192 | 96 | 96 | 192 |
| All | 9 checks | 264 | 1,728 | 862 | 862 | 1,724 |

The four failing groups were AA, AB, AC and AD in the first fresh episode of 7612, one group each. All four programs start with A. They can share an underlying read, so four group failures need not imply four independent weaknesses. Practice, validation and fresh development are shown separately. The combined row checks arithmetic. It cannot establish unseen-table performance or a learned sequencing result.

## Checks and cost

- Each census covered two tables, two row orders, two operations per table, both key and value requests and all twelve keys. All 50,688 requests used the reader’s full-vocabulary generation and stop check. The table already measured in the original study reproduced its recorded responses.
- The online path verification added 20,736 actual reads. The supplied loop and offline join agreed on all individual events, group identities, decisions, scores and call counts. The frozen reader and RNG checks passed. No training occurred in this control.
- Each Tesla P4 ran one frozen history. The three measured evaluation times were 132.633, 132.492, 131.378 seconds in seed order. Their sum, 396.502 device-seconds, includes census collection and validation. It excludes setup. Peak allocation was 365,420,544 bytes per device and peak reservation was 509,607,936 bytes. The two peaks overlap.
- The [reproduction guide](../REPRODUCE.md) describes the separate replay and controller source trees. Run the registered bridge for parent indices 18–20 only on an allocated device with verified anchors. In each private bridge receipt read the `controls.panels` entries and the `panels` proof of the exhaustive single reads. For each two-letter pair sum `groups`, `original` and `strict` in `scores`. Classify by whether both letters are in AB or both are in CD. Keep practice out of development comparisons.

The next comparison tests whether a controller can choose its own two operations. Both curricula have eight practiced pairs and eight withheld pairs. Five pairs, AD, BA, BD, CB and DB, are withheld in both. BA is a reversal of a practiced pair in the balanced curriculum. In the concentrated curriculum neither ordering is practiced. Any difference there can reflect several changes in the examples, including reverse-order exposure.
