# Frozen readers and learned instructions

These are complete training intervals with an offline join of the frozen reader’s actual outputs. Each caller sees only its chosen stopped response. Online timing and transfer require separate verification.

| Seed | Program mix | Split | Strict BA at 9,216 | At 12,288 | Retained | Lost | Gained | Retained familiar | CPU training s |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | binary | practice | 0/768 | 0/768 | 0 | 0 | 0 | 761/2304 | 72.91 |
| 7612 | binary | validation | 0/576 | 0/576 | 0 | 0 | 0 | 569/1728 | 72.91 |
| 7612 | binary | fresh | 0/576 | 0/576 | 0 | 0 | 0 | 570/1728 | 72.91 |
| 7612 | concentrated | Pending | — | — | — | — | — | — | — |
| 7612 | balanced | Pending | — | — | — | — | — | — | — |
| 7612 | curriculum | Pending | — | — | — | — | — | — | — |
| 7613 | binary | practice | 0/768 | 0/768 | 0 | 0 | 0 | 768/2304 | 73.18 |
| 7613 | binary | validation | 0/576 | 0/576 | 0 | 0 | 0 | 576/1728 | 73.18 |
| 7613 | binary | fresh | 0/576 | 0/576 | 0 | 0 | 0 | 576/1728 | 73.18 |
| 7613 | concentrated | Pending | — | — | — | — | — | — | — |
| 7613 | balanced | Pending | — | — | — | — | — | — | — |
| 7613 | curriculum | Pending | — | — | — | — | — | — | — |
| 7614 | binary | practice | 0/768 | 0/768 | 0 | 0 | 0 | 768/2304 | 72.30 |
| 7614 | binary | validation | 0/576 | 0/576 | 0 | 0 | 0 | 576/1728 | 72.30 |
| 7614 | binary | fresh | 0/576 | 0/576 | 0 | 0 | 0 | 576/1728 | 72.30 |
| 7614 | concentrated | Pending | — | — | — | — | — | — | — |
| 7614 | balanced | Pending | — | — | — | — | — | — | — |
| 7614 | curriculum | Pending | — | — | — | — | — | — | — |

Each step needs a matching operation, register source, key and stop. An early or missing final answer fails. All six views must pass at both readings. Each seed has one training history.

[Complete aggregate counts](scores.json) · [Protocol](../PLAN.md)

## Did the same instruction still work on new tables?

We keep the program fixed and vary the starting key and row order. Each group must pass its original and both edits at 9,216 and 12,288. The six-view test above also changes operations. This diagnostic leaves its threshold unchanged.

| Seed | Arm | Split | Practiced pairs | Held pairs | BA | BA gained | BA lost |
|---:|---|---|---:|---:|---:|---:|---:|
| 7612 | binary | validation | 1714/1728 | 0/576 | 0/576 | 0 | 0 |
| 7612 | binary | fresh | 1715/1728 | 0/576 | 0/576 | 0 | 0 |
| 7613 | binary | validation | 1728/1728 | 0/576 | 0/576 | 0 | 0 |
| 7613 | binary | fresh | 1728/1728 | 0/576 | 0/576 | 0 | 0 |
| 7614 | binary | validation | 1728/1728 | 0/576 | 0/576 | 0 | 0 |
| 7614 | binary | fresh | 1728/1728 | 0/576 | 0/576 | 0 | 0 |
