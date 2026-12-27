# Can a controller follow the requested order when pointed at each instruction?

**Scope.** This follow-up was designed after seeing the
[observed actions](../E2-POLICIES/) on the binary task and before
opening the controller weights for this intervention. We already know
that the unassisted controller substituted A→B for B→A. A→B was the
only mixed order in its lessons. This diagnostic asks where the
substitution happens. It gives no additional practice.

## What can affect a decision?

Each [controller](../../../../sss_integration/learned/controller.py)
sees the two instructions and the starting key. Its second decision
uses its earlier hidden state and a flag indicating whether a usable
key was returned. The caller handles the returned symbol and table
separately. The policy cannot observe either value. For a fixed model
there are therefore just 4 orders × 12 starting keys to inspect under
a successful read. Repeating a key over hundreds of tables would
inflate the apparent sample size.

Use all three E2 binary controllers at 9,216 and 12,288 updates. Freeze
the learned parameters. Check the saved file and model identities,
the position codes and evaluation mode. Start from a zero hidden state
and status 0. Ask for the second decision with status 1. This is a
conditional calculation. It does not issue a read. If the first
decision could not request a continuing read, mark the second decision
as hypothetical and score the whole pair as failed. A status of 1
does not imply that the intermediate symbol is correct.

## Interventions decided before inspection

| Setting | First decision | Second decision |
| --- | --- | --- |
| Native | Learned attention | Learned attention |
| First only | Point at slot 1 | Learned attention |
| Second only | Learned attention | Point at slot 2 |
| Both | Point at slot 1 | Point at slot 2 |
| Reverse | Point at slot 2 | Point at slot 1 |
| Equal | Mean of both slots | Mean of both slots |

Replace only the two attention weights. Keep each slot's symbol and
position features together. Recompute the recurrent state after every
decision, including the first intervention. Reverse is a wrong-order
control. Equal removes access to order for a fixed multiset. Under
equal weighting A→B and B→A must yield the same two outputs for the
same starting key. A second implementation control swaps physical
storage together with positions and addresses. Native logits and state
must agree with the existing implementation and with that permutation.
Do not infer successful reasoning from attention weights alone.

Report all four orders and all keys for every seed and reading. Score
both relation choices and all eight binary decisions (table, relation,
key source and stop for both calls). Give the relation margin toward
the requested operation, native attention to the requested slot and
the change in complete decisions on the same keys. Check the first
operation with the second held fixed and then the second with the
first held fixed. Include losses on practiced orders.

If pointing to each instruction fixes the missing order while preserving
the practiced orders, this supports a contribution from how instructions
are selected. If even the forced context fails, examine how the selected
information is used. Neither outcome proves an exclusive cause. A forced
context may be unfamiliar, and the first intervention also changes the
second hidden state. The six settings are diagnostics of frozen policy
decisions. They cannot establish endpoint accuracy, free execution,
a learned repair, or transfer to new graphs. Those claims require their
own tests, including the original reader and unchanged interventions.
