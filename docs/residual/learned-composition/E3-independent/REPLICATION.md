# Which unfamiliar instructions did the controllers retain?

All 30,451,712 reader parameters stayed frozen. Each 24,648-parameter controller received action targets and responses from its own reader’s single-call census. These are offline development results. Online verification and confirmation are separate.

![Retained paths by program, controller and seed](orders.svg)

Each seed contributes one paired comparison. A group counts only if it passed at both 9,216 and 12,288 updates. The table cells below show **original / fixed instruction / all six views**, out of 144. Fixed instruction also checks a changed key and reordered rows. The remaining views change the program and can cross practice boundaries.

Balanced practice includes AB, DA and BC, the reverses of BA, AD and CB. Neither arm practiced BD or DB. Those two orders involve the same unordered pair. Several pairings change together, which limits conclusions about any one pairing.

## Fresh

| Seed | Practice | BA | AD | CB | BD | DB |
|---:|---|---:|---:|---:|---:|---:|
| [7612](../E3-7612/MATRIX.md) | Concentrated | 132 / 120 / 120 | 144 / 142 / 47 | 144 / 144 / 144 | 84 / 36 / 36 | 144 / 144 / 144 |
| [7612](../E3-7612/MATRIX.md) | Balanced | 144 / 144 / 144 | 144 / 142 / 142 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |
| [7613](../E3-7613/MATRIX.md) | Concentrated | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |
| [7613](../E3-7613/MATRIX.md) | Balanced | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |
| [7614](../E3-7614-independent/MATRIX.md) | Concentrated | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |
| [7614](../E3-7614-independent/MATRIX.md) | Balanced | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |

### Difference in strict paths

Subtract concentrated from balanced for the same requests within each seed. A positive count favors balanced practice. The final row counts all 720 groups. The mean gives each training history equal weight. See each linked matrix for paired uncertainty across table sets within that history.

| Program | 7612 | 7613 | 7614 | Mean in percentage points | Across seeds |
|---|---:|---:|---:|---:|---|
| BA | +24 | 0 | 0 | +5.56 | Includes a tie |
| AD | +95 | 0 | 0 | +21.99 | Includes a tie |
| CB | 0 | 0 | 0 | +0.00 | Tied in every history |
| BD | +108 | 0 | 0 | +25.00 | Includes a tie |
| DB | 0 | 0 | 0 | +0.00 | Tied in every history |
| All five | +227 | 0 | 0 | +10.51 | Includes a tie |

### Turnover between schedules

These counts compare already retained groups. Gained means only balanced retained the group. Lost means only concentrated retained it.

| Seed | Program | Both | Gained | Lost | Neither | Total |
|---:|---|---:|---:|---:|---:|---:|
| 7612 | BA | 120 | 24 | 0 | 0 | 144 |
| 7612 | All five | 491 | 227 | 0 | 2 | 720 |
| 7613 | BA | 144 | 0 | 0 | 0 | 144 |
| 7613 | All five | 720 | 0 | 0 | 0 | 720 |
| 7614 | BA | 144 | 0 | 0 | 0 | 144 |
| 7614 | All five | 720 | 0 | 0 | 0 | 720 |

## Validation

| Seed | Practice | BA | AD | CB | BD | DB |
|---:|---|---:|---:|---:|---:|---:|
| [7612](../E3-7612/MATRIX.md) | Concentrated | 132 / 120 / 116 | 142 / 139 / 50 | 144 / 144 / 144 | 84 / 36 / 35 | 144 / 144 / 144 |
| [7612](../E3-7612/MATRIX.md) | Balanced | 144 / 144 / 140 | 142 / 139 / 139 | 144 / 144 / 144 | 144 / 144 / 140 | 144 / 144 / 144 |
| [7613](../E3-7613/MATRIX.md) | Concentrated | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |
| [7613](../E3-7613/MATRIX.md) | Balanced | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |
| [7614](../E3-7614-independent/MATRIX.md) | Concentrated | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |
| [7614](../E3-7614-independent/MATRIX.md) | Balanced | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 | 144 / 144 / 144 |

### Difference in strict paths

Subtract concentrated from balanced for the same requests within each seed. A positive count favors balanced practice. The final row counts all 720 groups. The mean gives each training history equal weight. See each linked matrix for paired uncertainty across table sets within that history.

| Program | 7612 | 7613 | 7614 | Mean in percentage points | Across seeds |
|---|---:|---:|---:|---:|---|
| BA | +24 | 0 | 0 | +5.56 | Includes a tie |
| AD | +89 | 0 | 0 | +20.60 | Includes a tie |
| CB | 0 | 0 | 0 | +0.00 | Tied in every history |
| BD | +105 | 0 | 0 | +24.31 | Includes a tie |
| DB | 0 | 0 | 0 | +0.00 | Tied in every history |
| All five | +218 | 0 | 0 | +10.09 | Includes a tie |

### Turnover between schedules

These counts compare already retained groups. Gained means only balanced retained the group. Lost means only concentrated retained it.

| Seed | Program | Both | Gained | Lost | Neither | Total |
|---:|---|---:|---:|---:|---:|---:|
| 7612 | BA | 116 | 24 | 0 | 4 | 144 |
| 7612 | All five | 489 | 218 | 0 | 13 | 720 |
| 7613 | BA | 144 | 0 | 0 | 0 | 144 |
| 7613 | All five | 720 | 0 | 0 | 0 | 720 |
| 7614 | BA | 144 | 0 | 0 | 0 | 144 |
| 7614 | All five | 720 | 0 | 0 | 0 | 720 |
