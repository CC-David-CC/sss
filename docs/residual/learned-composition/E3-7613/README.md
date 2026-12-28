# Frozen readers and learned instructions

These are complete training intervals with an offline join of the frozen reader’s actual outputs. Each caller sees only its chosen stopped response. Online timing and transfer require separate verification.

| Seed | Program mix | Split | Strict BA at 9,216 | At 12,288 | Retained | Lost | Gained | Retained familiar | CPU training s |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | binary | Pending | — | — | — | — | — | — | — |
| 7612 | concentrated | Pending | — | — | — | — | — | — | — |
| 7612 | balanced | Pending | — | — | — | — | — | — | — |
| 7612 | curriculum | Pending | — | — | — | — | — | — | — |
| 7613 | binary | Pending | — | — | — | — | — | — | — |
| 7613 | concentrated | practice | 768/768 | 768/768 | 768 | 0 | 0 | 6144/6144 | 71.80 |
| 7613 | concentrated | validation | 144/144 | 144/144 | 144 | 0 | 0 | 1152/1152 | 71.80 |
| 7613 | concentrated | fresh | 144/144 | 144/144 | 144 | 0 | 0 | 1152/1152 | 71.80 |
| 7613 | balanced | practice | 768/768 | 768/768 | 768 | 0 | 0 | 6144/6144 | 72.32 |
| 7613 | balanced | validation | 144/144 | 144/144 | 144 | 0 | 0 | 1152/1152 | 72.32 |
| 7613 | balanced | fresh | 144/144 | 144/144 | 144 | 0 | 0 | 1152/1152 | 72.32 |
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
| 7613 | concentrated | validation | 1152/1152 | 1152/1152 | 144/144 | 0 | 0 |
| 7613 | concentrated | fresh | 1152/1152 | 1152/1152 | 144/144 | 0 | 0 |
| 7613 | balanced | validation | 1152/1152 | 1152/1152 | 144/144 | 0 | 0 |
| 7613 | balanced | fresh | 1152/1152 | 1152/1152 | 144/144 | 0 | 0 |
