# Does the first lookup change when the ending changes?

This is a frozen packet reader test design and a software fixture. It contains no trained reader results. It addresses one possible failure in [the two-step task](../learned-composition/E1-ANCHOR.md). A request supplies a starting key, a table and two instructions. BB and BA have the same first lookup. A reader trained with AA, AB and BB could take B as a cue for BB, even when it should finish with A.

For a BA request, borrow **only how strongly each head prefers each record** in the matching BB request. Recompute the read using BA's own values. Check whether this changes the next lookup and the final stopped answer. The answer to BB differs from the answer to BA by construction. Score both.

## What changes

[The diagnostic](../../../sss_integration/reader_head_transplant.py) observes the unaveraged prompt weights in the fourth [packet block](../../../sss_integration/structured_teaching.py). This block reads 24 packet values at the answer prompt. There are no header or non-row probabilities in that distribution. Sequence attention combines four tokens per fact and includes other positions. The diagnostic rejects sequence readers.

For each receiving head let R be its mass on the row positions and D the donor's mass on those positions. Replace the weight on row i by R times the donor's weight on i divided by D. Keep every non-row weight. If R or D is zero, leave that head unchanged. Record each zero count, the size of their union and maximum absolute mass error on each forward. The numerical tests include partial mass and head-specific zeros. Unchanged heads use the original bits.

Change just the prompt vector entering the output projection. Keep the recipient's request, keys, values, second instruction, residuals and other positions. Downstream layers execute normally. A changed answer can affect the subsequent stop call. Use the recipient's generated symbol for that call. No teaching or donor symbol is inserted. The same intervention applies at the prompt on the symbol forward and all four normal stop forwards. Each forward must reproduce the unmodified input to the projection at the answer positions before a change is applied.

## Paired controls

Every input receives all eight conditions. Construct partners on the identical ordered table for each view. For reordered facts, rebuild both partners from that same reordered table. Repeat on the adjacent input key, including the wrap from 11 to 0.

|Condition|First read|
|---|---|
|Native|Ordinary free decoding|
|Self|Replace each head with its own captured preferences. All observed tensors and generated outputs must agree exactly.|
|Sibling|Flip only the ending of the donor's program. On BA, borrow from BB.|
|Wrong key|Borrow from BB at the next input key. Its correct first record is different.|
|Heads|Rotate the sibling donor's head assignments by one.|
|Rows|Rotate each donor head's 24 weights by its one-based head number, keeping the recipient's row positions.|
|First|Concentrate the available row mass on the true first record.|
|Wrong first|Concentrate that mass on the true first record for the next key.|

Use the same comparisons on AA receiving AB and AB receiving AA. Report BB receiving BA separately as a reverse-direction check. Keep seed, training history, checkpoint, panel, view and direction separate. Compare each intervention with native on exactly the same requests. A full study needs a fixed reader list, compute allocation and verified parent identities before any scoring.

## What counts as improvement

Use the average of the applied head weights for the block-four rank and the reader's own block-six weights for the second rank. Require a unique maximum for a clean top choice. Report ties, mass and changes of rank. The first rank after replacement is partly supplied by design. It cannot by itself demonstrate that the reader used the information.

Cross retained, lost, gained and missed top choices separately against those four outcomes for final correctness. Also count simultaneous first, second and answer gains on the same requests. A correct answer needs the symbol and the stop. Count valid answers to the other program separately. Check whether changed keys still change the answer appropriately and equivalent orderings still give the correct answer. Preserve losses even on familiar instructions.

A selective gain for the matching sibling over both misaligned donors and wrong-key input would motivate a further test of address use. Improvements under every perturbation could have another cause. A correct supplied first record with no improvement at the second or final step leaves the transformation, later reads and decoding open. A forced read can itself disrupt useful mixtures. This is a test of one intervention at one block.

## Local software check

Run in a CPU PyTorch environment from the repository root.

```sh
python -B -m unittest sss_integration.test_reader_head_transplant
```

[The tests](../../../sss_integration/test_reader_head_transplant.py) use a small randomly initialized reader and deterministic tables. They check the recipient values independently, all four programs, key and order controls, unchanged positions, exact self behavior, stop handling and cleanup after errors. The module has no checkpoint loader or training entry point.
