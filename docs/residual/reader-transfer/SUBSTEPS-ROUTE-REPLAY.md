# Replaying a frozen exchange

This is the execution path for the [registered comparison](SUBSTEPS-ROUTE-EXCHANGE.md).
The small tests use one practice table and a randomly initialized CPU
model. They check the mechanics only. No study score is implied.

Run the [plan tests](../../../sss_tests/test_reader_route_exchange.py)
and [optional adapter tests](../../../sss_tests/test_reader_route_exchange_torch.py)
in an environment with PyTorch.

```sh
python -B -m unittest sss_tests.test_reader_route_exchange sss_tests.test_reader_route_exchange_torch
```

First verify the [training reports](SUBSTEPS-ROW-REPLAY.md). Use the
[registered order](../../../sss/suites/ascii_school/reader_route_exchange.py)
with zero-based INDEX. The original layout uses the corresponding
longer history. For the other two use the branch's own checkpoint.
Each FOLDER holds the unmodified run manifest and its compressed
step files. RECEIPT contains the archive SHA-256, length in bytes
and elapsed seconds. Take CHECKPOINT, MODEL and PARENT from the
independently verified report's sha256, final row model and design
parent. Supply the matching read-only checkpoint stream on descriptor
8. Preserve a separate log for every attempt. The original model
stack, exclusive device and resource checks apply before launch.

```sh
python -B -m sss_integration.reader_route_exchange "$FOLDER" "$RECEIPT" \
  "$INDEX" "$CHECKPOINT" "$MODEL" "$PARENT" --source-fd 8 8<"$SNAPSHOT"
```

The [adapter](../../../sss_integration/reader_route_exchange.py) checks
the full saved native scores on each panel, including private group
membership. It then collects weights from a free generation over all
4,608 requests in each panel. Each head's
prompt weights come from the donor's matching pass. The second pass
uses the corresponding donor weights at stop generation. Only the
recipient's own symbol is fed back. Donor states and logits never
enter the recipient.

Each of the 15 conditions adds 4,608 requests per panel and two
forward passes per request. Donor collection and the unchanged
multi-layer replay are extra. The per-condition seconds include
the patched forwards and scoring. Total elapsed time also includes
loading, replay and collection. Record process startup and transfer
cost separately. Use the emitted aggregates for matched counts and
keep all original clocks intact.

## Audit an entire reading

Save one aggregate as `routes-SEED-LAYOUT-STEP.json` per endpoint
in OUT. The [independent checker](../../../tools/residual/reader_route_exchange.py)
binds the endpoint to its training report, compares native program
totals and ranks, and verifies that every instruction edit has the
same counts in reverse. It checks the 22 paired changes and all 15
conditions. The shorter command requires nine complete records.
The longer one requires all eighteen. Record incomplete and failed
readings separately.

```sh
python -BS -m tools.residual.reader_route_exchange "$OUT" 196608
python -BS -m tools.residual.reader_route_exchange "$OUT" 245760
```

Each line reports one target against its baseline and negative
control. Signed changes use the baseline. Passing also requires
beating the negative control. Read the two panels separately before
using the combined indicator. A loss on familiar AB remains visible
even when BA improves. The report describes the induced behavior
under this intervention.

## Which starts improve against both controls?

This supplementary [overlap check](../../../tools/residual/reader_route_overlap.py)
was specified before running the frozen exchanges. It uses the same
aggregates and leaves the registered decision and clocks unchanged.
For example, an original BA request can pass under Repeat and fail
under both Self and Shift. The two paired counts tell us how many
answers Repeat gained against each control, but omit which starts
belong to both gains.

If Repeat has E correct answers with stops and gains G and H over
the two controls, the number it alone answers correctly is between
max(0, G + H − E) and min(G, H). Both gain sets are subsets of
those E successes. To require a correct reorder pair as well, with
R such pairs under Repeat, use max(0, G + H + R − 2E) through
min(G, H, R). The same calculation with correct answers having
both ranks right gives a separate range. These tests concern the
target's reorder and ranks. Both controls must fail the original.

AB and BA share the table and starting key but can succeed on
different inputs. Intersect the first range with the count of AB
originals kept from baseline to target, this time using all 576
starts. Separately do the same for AB losses. When the lower bound
is zero and the upper bound positive, the overlap is unresolved.
Never add the separate ranges or infer a joint event from their
upper bounds.

With the correct second key supplied, the only two eligible records
have that key and differ in operation. A second-row ranking error
then means the other operation ranked first. Leave that count blank
when the key is unrestricted. Count wrong responses despite both
correct ranks separately, including missing stops. These are
diagnostics of the intervention. They cannot establish that the
reader can return a usable key to another call.

```sh
python -B -m unittest sss_tests.test_reader_route_overlap sss_tests.test_reader_route_exchange_torch
python -BS -m tools.residual.reader_route_overlap "$OUT" 196608
python -BS -m tools.residual.reader_route_overlap "$OUT" 245760
```
