# Does balancing the next instruction help? Reader 7613

**Both controllers passed all 2,304 groups on both development panels by the first reading after training began.** They kept passing at each later reading, including all 144 B-then-A groups. The measured difference between schedules is zero for this reader. An advantage before 3,072 updates could be invisible at this sampling interval.

[All 16 orders](MATRIX.md) · [Late readings](README.md) · [All five measurements](scores.json) · [Supplied caller](../E3-SUPPLIED/FINDINGS.md) · [First seed](../E3-7612/FINDINGS.md) · [Registered comparison](../PLAN.md)

The two controllers started with identical parameters and the same frozen reader. They saw the same tables and starting keys, the same number of occurrences of each letter in each position and the same totals for repeated letters and cross-table transitions. In concentrated practice B always led to B. In balanced practice every first letter had two successors. **Several pairs changed together**, so the comparison cannot isolate the effect of a single pairing.

## Did the controller keep using the right order?

A strict group requires the right actions, returned key, answer and stops for all six views. Retained means the same group passed at both 9,216 and 12,288 updates. Gained and lost compare the second reading to the first within a training run. The five common withheld orders are AD, BA, BD, CB and DB. Each uses 12 starting keys on each of 12 table pairs. Their unweighted mean equals the fraction passed out of 720.

| Panel | Training | BA 9,216 /144 | BA 12,288 /144 | BA retained | BA gained | BA lost | Five original /720 | Five fixed order /720 | Five strict /720 | Mean strict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fresh | Concentrated | 144 | 144 | 144 | 0 | 0 | 720 | 720 | 720 | 100.0% |
| Fresh | Balanced | 144 | 144 | 144 | 0 | 0 | 720 | 720 | 720 | 100.0% |
| Validation | Concentrated | 144 | 144 | 144 | 0 | 0 | 720 | 720 | 720 | 100.0% |
| Validation | Balanced | 144 | 144 | 144 | 0 | 0 | 720 | 720 | 720 | 100.0% |

The last four columns require retention. Original uses one version. Fixed order also requires the edits that preserve the instruction, while strict includes the edits that change it.

## What changed on the same requests?

These gains and losses compare **balanced against concentrated**, using retained strict groups on identical requests. Each order has 144 groups. See the [matrix](MATRIX.md) for differences and intervals based on whole table pairs. The two development panels share a training history.

| Panel | Order | Concentrated | Balanced | Both | Gained | Lost | Difference |
|---|---|---:|---:|---:|---:|---:|---:|
| Fresh | AD | 144 | 144 | 144 | 0 | 0 | 0 |
| Fresh | BA | 144 | 144 | 144 | 0 | 0 | 0 |
| Fresh | BD | 144 | 144 | 144 | 0 | 0 | 0 |
| Fresh | CB | 144 | 144 | 144 | 0 | 0 | 0 |
| Fresh | DB | 144 | 144 | 144 | 0 | 0 | 0 |
| Fresh | All five | 720 | 720 | 720 | 0 | 0 | 0 |
| Validation | AD | 144 | 144 | 144 | 0 | 0 | 0 |
| Validation | BA | 144 | 144 | 144 | 0 | 0 | 0 |
| Validation | BD | 144 | 144 | 144 | 0 | 0 | 0 |
| Validation | CB | 144 | 144 | 144 | 0 | 0 | 0 |
| Validation | DB | 144 | 144 | 144 | 0 | 0 | 0 |
| Validation | All five | 720 | 720 | 720 | 0 | 0 | 0 |

The first reader, 7612, retained 491 of 720 fresh groups across these five orders with concentrated practice and 718 with balanced practice. Here each arm retained 720. **Practicing only BB after B did not force this controller to repeat B on the withheld orders.** It had also seen changing instructions elsewhere in its lessons. The broader experience could have helped it generalize. We cannot determine from these counts which feature it used, or separate the effect of the controller initialization from other differences between seeds.

The paired intervals in the matrix describe variation across these tables within one training history. A zero-width interval when every group succeeds offers no estimate of variation between training runs. We need the third paired history and independent live checks before drawing a broader conclusion.

## What did the controllers actually call?

Each column shows the executed pair for each of the 144 original requests for that order. Choosing the requested operations can still produce a wrong key or answer. The [action counts](actions.json) include source, termination and reader failures.

| Panel | Training | Updates | Requested AD | BA | BD | CB | DB |
|---|---|---:|---|---|---|---|---|
| Fresh | Concentrated | 9,216 | AD × 144 | BA × 144 | BD × 144 | CB × 144 | DB × 144 |
| Fresh | Concentrated | 12,288 | AD × 144 | BA × 144 | BD × 144 | CB × 144 | DB × 144 |
| Fresh | Balanced | 9,216 | AD × 144 | BA × 144 | BD × 144 | CB × 144 | DB × 144 |
| Fresh | Balanced | 12,288 | AD × 144 | BA × 144 | BD × 144 | CB × 144 | DB × 144 |
| Validation | Concentrated | 9,216 | AD × 144 | BA × 144 | BD × 144 | CB × 144 | DB × 144 |
| Validation | Concentrated | 12,288 | AD × 144 | BA × 144 | BD × 144 | CB × 144 | DB × 144 |
| Validation | Balanced | 9,216 | AD × 144 | BA × 144 | BD × 144 | CB × 144 | DB × 144 |
| Validation | Balanced | 12,288 | AD × 144 | BA × 144 | BD × 144 | CB × 144 | DB × 144 |

## All sixteen orders

The practiced and withheld sets differ across schedules. The five shared withheld orders above are the matched comparison. A group here is assigned by its original request, even when an edit crosses into another family.

| Panel | Training | Practiced /1,152 | Withheld /1,152 | One table /1,152 | Two tables /1,152 | All /2,304 |
|---|---|---:|---:|---:|---:|---:|
| Fresh | Concentrated | 1152 | 1152 | 1152 | 1152 | 2304 |
| Fresh | Balanced | 1152 | 1152 | 1152 | 1152 | 2304 |
| Validation | Concentrated | 1152 | 1152 | 1152 | 1152 | 2304 |
| Validation | Balanced | 1152 | 1152 | 1152 | 1152 | 2304 |

## Cost and reproduction

Training updated a 24,648-parameter controller with AdamW for 12,288 steps of eight requests each. Each chosen call looked up the actual recorded response of the 30,451,712-parameter reader. This measures the learned policy against a verified census. A live execution check is separate. These CPU times omit queueing, save verification, reader training and the original census. Scoring includes the practice panel.

| Training | Training seconds | Scoring seconds | Training lookups | Scoring lookups | Training ms per retained fresh group across the five |
|---|---:|---:|---:|---:|---:|
| Concentrated | 71.796 | 20.550 | 196371 | 811008 | 99.72 |
| Balanced | 72.322 | 20.614 | 196373 | 811008 | 100.45 |

Use [the policy tree](../REPRODUCE.md), [banks](../banks.json) and [reader register](../parents.json). Select field practice at 49,152 updates for seed 7613. The checkpoint SHA-256 is `9f0b27b9a432848a260e806116b1781dd678bc464775a7ae49d0680c510c4ec8`. The common initial controller fingerprint is `41500b6e8577b3faf6989eb86fa814fbc26b810566cc528a1b06c995591733c4`.

From an isolated analysis checkout on an authorized CPU, point the variables at the two completed private policy directories and a new destination.

```sh
python3 -BS -m tools.residual.learned.policies --by-instruction \
  "$OUT" "$CONCENTRATED" "$BALANCED"
python3 -BS -m tools.residual.learned.action_pairs \
  "$OUT/scores.json" "$OUT/actions.json" "$CONCENTRATED" "$BALANCED"
python3 -BS -m tools.residual.learned.order_matrix "$OUT" \
  --scores-sha256 b80e3d3a0aff2dca2ca1ad95a61b0b19da31dd40eeb9f0aadca6cdd734d29409 \
  --actions-sha256 0b947c17f0ec44c0e9ace75e583c054093d47f267edd32f50a1ed800f2291d1c
```

The two hashes refer to these exact records. A new fit has its own timings and hashes. Verify it separately. The confirmation set stayed sealed.
