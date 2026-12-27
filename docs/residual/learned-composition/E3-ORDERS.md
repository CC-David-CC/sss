# What would distinguish following the order from a shortcut?

**Interpretation guide recorded before E3 controller training.** The [registered study](PLAN.md) compares two complete practice schedules. It keeps BA as the primary test and reports all five common withheld pairs with equal weight. This guide sets out additional descriptive checks. It changes no training, evaluation, selection or confirmation rule.

The [two-letter controllers](E2-POLICIES/FINDINGS.md) ran AB on BA requests. Three simple rules would have behaved identically on all four two-letter programs. A caller could put the letters in ascending order, use the only practiced mixed pair whenever the letters differ, or recognize the unordered pair and retrieve a familiar sequence. Those observations cannot tell us which rule was learned.

## Where the four-letter tests differ

A and B use the first table. C and D use the second. A and C select the first relation in their table. B and D select the second. Each row below has **144 original groups** per development panel and seed, from 12 table pairs × 12 keys.

| Request | Tables | Reverse | Reverse practiced in concentrated | Reverse practiced in balanced | Ascending call order | Repeat the first operation |
|---|---|---|---|---|---|---|
| AD | Across | DA | No | Yes | AD | AA |
| BA | Same | AB | No | Yes | AB | BB |
| BD | Across | DB | No | No | BD | BB |
| CB | Across | BC | No | Yes | BC | CC |
| DB | Across | BD | No | No | BD | DD |

Read both chosen operations from the [action audit](../../../tools/residual/learned/action_pairs.py) for the original, changed starting key and reordered rows. Include incomplete requests. A cell where two predictions coincide cannot decide between them. Order agreement by itself says nothing about register choice or whether the reader returned the correct stopped value.

- **AD** distinguishes ascending order from copying the practiced reverse in the balanced arm. The former predicts AD and the latter predicts DA.
- **BA and CB** expose errors on descending requests, but ascending order and the practiced reverse predict the same pair in the balanced arm. DA in balanced practice and CA and DC in concentrated practice also check whether a simple ascending rule can explain the *whole* policy.
- **BD and DB** present the same two operations with neither order practiced in either arm. Test both directions separately. These cases require crossing tables while retaining the same relation index. They cover one unordered pair, so strong results here still need replication with other relations.

## How to read the scores

For each seed and panel, first compare the same 144 BA groups at 9,216 and 12,288 updates. Report original paths and final answers separately, then retention on three unchanged-instruction views and the registered six views. Report lost and gained IDs and paired table uncertainty. Inspect reverse exposure for AD, BA and CB alongside BD and DB, preserving all five individual estimates and the original 720-group denominator.

Differences can reflect the mix of practiced sequences, transition frequencies and exposure to each reverse. In particular the two groups above differ in relation and table structure. No single one of these changes is isolated here. The [proposed 26-letter comparison](ALPHABET-PROPOSAL.md) would give us 156 unseen orders with a practiced reverse and 182 with both orders unseen. It can test how far the pattern extends across pairs.

[Practice matrix source](../../../sss/suites/ascii_school/learned/curriculum.py) · [Frozen reader controls](E3-CONTROLS/README.md) · [Study index](README.md)
