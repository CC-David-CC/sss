# Frozen readers and learned instructions

These are complete training intervals with an offline join of the frozen reader’s actual outputs. Each caller sees only its chosen stopped response. Online timing and transfer require separate verification.

| Seed | Program mix | Split | Strict BA at 9,216 | At 12,288 | Retained | Lost | Gained | Retained familiar | CPU training s |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | binary | Pending | — | — | — | — | — | — | — |
| 7612 | concentrated | practice | 635/768 | 762/768 | 635 | 0 | 127 | 5911/6144 | 72.19 |
| 7612 | concentrated | validation | 116/144 | 140/144 | 116 | 0 | 24 | 1102/1152 | 72.19 |
| 7612 | concentrated | fresh | 120/144 | 144/144 | 120 | 0 | 24 | 1112/1152 | 72.19 |
| 7612 | balanced | practice | 762/768 | 762/768 | 762 | 0 | 0 | 6100/6144 | 71.41 |
| 7612 | balanced | validation | 140/144 | 140/144 | 140 | 0 | 0 | 1134/1152 | 71.41 |
| 7612 | balanced | fresh | 144/144 | 144/144 | 144 | 0 | 0 | 1148/1152 | 71.41 |
| 7612 | curriculum | Pending | — | — | — | — | — | — | — |
| 7613 | binary | Pending | — | — | — | — | — | — | — |
| 7613 | concentrated | Pending | — | — | — | — | — | — | — |
| 7613 | balanced | Pending | — | — | — | — | — | — | — |
| 7613 | curriculum | Pending | — | — | — | — | — | — | — |
| 7614 | binary | Pending | — | — | — | — | — | — | — |
| 7614 | concentrated | Pending | — | — | — | — | — | — | — |
| 7614 | balanced | Pending | — | — | — | — | — | — | — |
| 7614 | curriculum | Pending | — | — | — | — | — | — | — |

Each step needs a matching operation, register source, key and stop. An early or missing final answer fails. All six views must pass at both readings. Each seed has one training history.

[Complete aggregate counts](scores.json) · [Protocol](../PLAN.md)

## Did the same instruction still work on new tables?

We keep the program fixed and vary the starting key and row order. Each group must pass its original and both edits at 9,216 and 12,288. The six-view test above also changes operations. This diagnostic leaves its threshold unchanged.

| Seed | Arm | Split | Practiced pairs | Held pairs | BA | BA gained | BA lost |
|---:|---|---|---:|---:|---:|---:|---:|
| 7612 | concentrated | validation | 1142/1152 | 1010/1152 | 120/144 | 24 | 0 |
| 7612 | concentrated | fresh | 1148/1152 | 1016/1152 | 120/144 | 24 | 0 |
| 7612 | balanced | validation | 1142/1152 | 1142/1152 | 144/144 | 0 | 0 |
| 7612 | balanced | fresh | 1148/1152 | 1148/1152 | 144/144 | 0 | 0 |
