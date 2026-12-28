# Will a live reader reproduce each guided path?

This check follows the [discrete replay plan](PLAN.md). The earlier action measurements and the original native and supplied online results were known when we chose the reader. The comparison covers validation for reader 7614 at both designated readings before any expansion. This is one of the development panels. No new fit, selection of examples or change to the blind bank.

Use the same 48 tables, 12 keys, four binary programs and six views. Recompute a complete reference with the recorded stopped calls and compare it with fresh calls to the frozen reader. For both callers use the same binary policy, evaluated on CPU, with the same order, chunks and state reset. Use the plain symbol handoff with real first symbols. Shift a valid first key by one modulo 12 only in the shifted variant. There is no oracle key, target read, forced action or retry. In every condition the model predicts its own symbol and stop. Interventions that give no improvement remain in the comparison.

Run one supplied reference plus seven conditions at each of 9,216 and 12,288 controller updates. Reuse the public native and supplied counts as a further check. Use the exact weights and activation interface from the [conditional comparison](../E2-POSITION/PLAN.md). Maximum cost is 15 × 27,648 = 414,720 live primitive calls. Cached joins and live calls are counted separately.

## Equality requirement

Require matching request identities, executed actions, key transport, emitted symbols and stops, raw event sequences, group flags, aggregate outcomes and actual call counts for **every** condition. Check each policy identity before and after evaluation, and keep the existing frozen-reader, storage and permission checks. Review the completed identities and costs for the full set, including failed attempts. Any missing result, changed source or discrepancy prevents a claim of exact replication. A score match alone is insufficient.

Compare the verified counts to the sealed offline reading. Report BA path, endpoint and all-six success as separate measures. This is an implementation check for a deterministic two-call interface. It cannot demonstrate that the unassisted policy learned to point at the right positions, or that the shortcut works with a continuous handoff.

## Paired calls on each device

All three independent jobs use exactly the same 7614 reader checkpoint and validation bank. Each job first repeats the full validation census on its own device, checks every answer and stop against the archived census and uses that identical tape for its comparison. This costs an additional 4,608 calls per job (48 tables × 2 serializations × 2 fields × 2 relations × 12 keys). The maximum **including** those checks is 428,544 live calls. Keep timing and job identity separate by bundle. Compare traces at both readings of an intervention on the same device wherever possible.

| Bundle | Conditions at both readings | Fifth evaluation |
| --- | --- | --- |
| Reference | Native, both slots | Supplied |
| Partial | First slot only, second slot only | Reverse at 9,216 |
| Contrast | Equal weights, both slots with shifted key | Reverse at 12,288 |

The reverse condition crosses devices. No speed comparison between devices. Report the cost of rerunning the census separately. The same reference tape on every device is necessary before accepting any join. Only aggregate scores, counts, times, proof digests and tests are eligible for release.
