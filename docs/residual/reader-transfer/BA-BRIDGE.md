# Can the second read use just the intermediate key?

**Offline plan, no measured intervention yet.** The
[existing diagnostics](paired/BA-DIAGNOSTIC.md) show first-row
success without reliable second-row selection or final answers.
Test whether a correct intermediate key rescues the later read
at the very same weights. A successful rescue would establish
conditional use under this interface. A failure could reflect an
unfamiliar interface, a stale first instruction or a weak decoder.

## Frozen panel and access

Use the original 24 BA endpoints at 2,304, then the same 24 at
12,288 and 49,152 as complete pairs become available. Keep both
architectures, all four objectives, three seeds and failures. The
2,304 results and first three packet 12,288 readings were known
before this plan. No intervention results were known. This is an
exploratory development diagnostic. Do not choose weights by scores.
No new training, prompts for practice, blind assessment, checkpoint
writes, changes to native execution, timing or labels.

Use only verified immutable copies on an authorized host outside
training slots, with exclusive device access if using a GPU. Defer
whenever a training job, controller reservation, storage guard or
archive transfer conflicts. One checkpoint at a time, one hour
maximum per bounded assessment, aggregate outputs only. Check
file size, digest, model identity, step, original seed, objective,
order and split against the archive and independent record before
loading. Keep evaluation mode and inference-only execution. Pin
runtime, precision, deterministic settings and batch size 32 to
the original scorer. Record every execution separately. Require
the unchanged forward to reproduce each native score, including
private group membership, on the same stack. Treat other stacks
as separate numerical replications. A mismatch blocks the comparison.
Verify unchanged weights, buffers and restored RNG state after
every intervention. Do not construct an optimizer.

Reuse the existing [six views and oracle](../../../sss/suites/ascii_school/reader_compose.py),
[ordered tables](../../../sss/suites/ascii_school/reader_address.py)
and [grader](../../../sss_integration/reader_compose_eval.py).
Report familiar and omitted originals separately on practice tables
(2,304 and 768) and validation tables (1,728 and 576). Group
membership stays assigned by original program. Keep row order,
repeated-edge membership and the original answer key for each
view. Repeat the exclusions and scan independently. No teacher
information enters the unchanged forward.

## One intervention at the fourth block

For the table maps f and g selected by the two operations, compute
only the first payload's key code z = f(k). The [model](../../../sss_integration/reader_compose.py)
has no dedicated emitted intermediate token. Use a controlled
substitution at **header position zero after block four**, before
block five. The same position encodes the request key in both
architectures. The [first-position attention](../../../sss_integration/structured_teaching.py)
is causal. It cannot read the instruction, table or answer prompt.

Build a lookup of the twelve first-position vectors from a separate
frozen forward at the same layer, indexed by the supplied key code.
Use dummy, constant suffixes and verify the resulting vectors are
invariant to suffix, instruction and table changes. Validate against
the native position for all keys. If position isolation fails, stop
this diagnostic and retain the failure. Do not substitute a row
state, final payload, second address, relation, complete prompt or
attention weights. Keep every other residual, all record states and
both operation embeddings unchanged at the intervention boundary.
No logit bias, answer supervision or trained adapter.

* **Native** has no hook. **Sham** uses the same replacement path
  with the original key k. Require identical free outputs and
  locations, with maximum absolute logit difference at most 0.0001.
* **Correct** writes only the vector for z. **Wrong** writes only
  the vector for (z + 1) modulo 12. Every map is a permutation,
  so the wrong code preserves frequency and must imply a different
  second answer. Keep the original scoring target in both arms.
  Report the fraction that instead follows the wrong key. Count
  cases where either injected key equals k, and report separately
  the subset where both alter k. Also separate fixed points where
  the correct intermediate equals the final symbol after recoding.
* **Predicted** obtains a key by indexing the input table at the
  block-four trace prediction. Record its locator success separately.
  This lookup is external help. Do not count direct extraction as a
  neural answer. Compare against a cyclic shift of these predictions
  within table and program, reporting accidental matches.

Construct the condition from the request for each view independently.
Run the same placement for each free symbol and stop pass. Feed the
model's generated symbol back for stop. Never pass the target symbol.
The planned contrast keeps duration, calls and placement matched
between correct and wrong arms. Time header construction, the
intervention and scoring separately from the original benchmark.
Log a failed or incomplete arm without replacing the paired model.

## Positive and negative controls

Require the independent solver to answer every group and every
wrong intermediate to produce a different oracle endpoint under
the same second operation. Require blind, constant and shifted-table
controls each at or below 5% strict. Check the learned one-operation
control for the corresponding seed and architecture at its verified
2,304 endpoint. Its original 90% retention gate passed only for
packet 7613 and 7614. Keep the four failures visible.

As a separate access test, request the second operation directly
from each frozen one-step reader on z and the matched wrong code.
Keep table and second instruction identical. The positive must
solve at least 90% of validation originals with correct z and
score at most 5% against the unchanged target with the wrong code.
Score its agreement with the wrong code's own oracle separately.
This externally decomposed call cannot certify the layer-four
interface. A failed access test precludes a specific claim about
bridge use for that cell. The existing all-seed failures preclude
an architecture ranking.

## Outcomes

At blocks two, four, six and eight retain the marginal locations,
trace predictions, target margins and response changes. At blocks
four and six cross first and second native hits with first and
second trace hits on the **same request**, then count exact answers
through stop in each joint cell. Check the first read is unchanged
by the intervention. Report the intermediate code predicted from
each source as a separate locator diagnostic. For every original
and matched edit count rescues, losses, both correct and flips
between native, sham, correct and wrong. Include all denominators.

Primary outcome is the change in complete withheld BA validation
groups for correct versus wrong and correct versus sham. Require
at least 29 of 576 net additional groups against each and a positive
lower bound from 2,000 paired resamples of 48 whole tables with
replacement using Random(7615), sorted indices 49 and 1,949.
Also require improved second-row hits and no loss of correct row
order or alternative-path invariance. Show every seed separately.
Report provisional rescue with failed gates as inconclusive.

For changed key and first relation, the intermediate must change.
Changing only the second relation holds the intermediate fixed but
must change the answer. Reordering records and taking the alternative
valid path must preserve both intermediate and answer. For each,
report both-correct counts, spurious flips and true-answer margins.
Separate AB versus BA with equal and different endpoints. A gain
in second hits without a gain in correct free answers motivates
a downstream use test. A gain only under oracle injection leaves
independent composition unresolved. This plan does not alter the
[long training decisions](BA-LONG.md).

## Design checks before checkpoint use

The [oracle fixture](../../../sss_tests/test_reader_ba_bridge.py)
enumerated every key and program on all 112 tables and all six
views. Each correct and wrong key code occurred once per view
per table and program. Wrong changed the second oracle answer
in all 32,256 calls. These are deterministic checks with repeated
requests across views.

The [miniature fixture](../../../sss_integration/test_reader_ba_bridge.py)
uses random untrained packet and sequential models. On CPU the
header vector after block four matched the dummy-suffix lookup
exactly on both symbol and stop passes. Sham preserved every
stage. The wrong code changed only position zero at the boundary,
and native replay after removing the hook preserved the logits
and weight digest. Generate separate lookup banks for the two
sequence lengths. Repeat the isolation and sham checks on every
actual checkpoint before interpreting an intervention.

```sh
python -BS -m unittest sss_tests.test_reader_ba_bridge
python -B -m unittest sss_integration.test_reader_ba_bridge
```

## Offline measurement fixture

The [panel scorer](../../../sss_integration/reader_ba_bridge.py)
accepts an already verified, frozen two-operation reader and the
original private scores for one split. The caller must first verify
the checkpoint, revision, order, device and split as above. Scoring
does not load a checkpoint or create an optimizer. It replays the
unchanged evaluation including private group membership and rejects
a mismatch before substitution. Only aggregate counts, summary
measurements, model digest and durations leave the scorer.

A second, hook-free forward supplies the frozen trace choices.
For each table, ordering and program, the code generator checks
the twelve starting keys in order. It obtains the first payload
from the input. It shifts trace predictions by one **within**
those twelve calls, even when a batch boundary cuts through them.
This preserves counts and permits accidental matches. It never
passes an answer to the free symbol or stop caller.

Each condition checks the same five forwards per batch of 32,
one for symbols and four for the corresponding generated stops.
The fourth-block header must match a dummy-suffix header on every
call. Both earlier stages must remain identical. The sham also
checks all decoded responses and native and trace choices. A
corrupted stop bank must fail and remove the hook. Separate
hash and RNG checks bracket each reading.

In the 16 original-request cells the bits mean native first,
native second, trace first and trace second, in that order.
For example, `1010` means both sources chose the first row
correctly and both missed the second. Each cell counts requests
and complete original answers including stop. Payload matches
are external location checks only. For each of the 15 pairs of
conditions the scorer records both correct, rescued, lost and
changed outputs on every view and across complete groups.
A change anywhere counts as a changed group. Resampling uses
the 48 intact tables for omitted validation only.

The CPU checks used untrained miniature readers of both kinds.
The end-to-end panel fixture used one practice table. It rejected
one changed native success bit. An injected stop error on a
reordered view cost one complete group while preserving all
originals. These tests establish scoring behavior only. The
trained interventions, direct learned one-step checks and
admission decisions remain pending.

```sh
python -B -m unittest sss_integration.test_reader_ba_bridge sss_integration.test_reader_compose
python -BS -m unittest sss_tests.test_reader_ba_bridge sss_tests.test_reader_ba_access
```

## Read-only endpoint runner

The [runner](../../../sss_integration/reader_ba_frozen.py) binds
one input stream to a seed, objective, step, archive size and SHA-256.
It checks the published aggregate, the entire private score history,
its reduction and retained counts, and the parameter digest. It
requires an unchanged native replay in each split. Individual masks
are used inside the check only. Supply the same isolated P4 and
deterministic environment as training. Use the existing external
resource and service guards, an empty output path and a verified
stream. No training slot may be displaced.

For an external one-step call the runner replaces **only the
request header** with the supplied key and second instruction.
Every resulting prompt must be present in the single-operation
bank including the original record order. Both conditions must
use each single-operation prompt exactly twice across the full
four-program bank. The runner actually executes the new batches
and requires their symbols and stops at all four stages to match
the corresponding single-operation calls. It scores both against
the original two-step answers, then records agreement with the
wrong key's own oracle separately. The access count check and the
original learned retention gate are distinct. A shifted-teaching
reader is always a negative control.

Rebuild the two-operation reference and [full paired block
files](BA-LONG.md#reproduction) before using a continuation.
Supply no block for 2,304, the complete first block for 12,288
and all four chronological blocks for 49,152. Use one invocation
per verified endpoint. The two examples require different receipts
and input streams.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
timeout 3600 python -B -m sss_integration.reader_ba_frozen "$ACCESS_OUT" 7613 packet_route 2304 "$ACCESS_SHA" "$ACCESS_BYTES" < "$ACCESS_STREAM"
timeout 3600 python -B -m sss_integration.reader_ba_frozen "$READ_OUT" 7613 packet_trace 12288 "$READ_SHA" "$READ_BYTES" --blocks "$BLOCK12288" < "$READ_STREAM"
python -B -m unittest sss_integration.test_reader_ba_frozen sss_integration.test_reader_ba_bridge sss_integration.test_reader_compose
```

The [CPU tests](../../../sss_integration/test_reader_ba_frozen.py)
checked both reference families, rejected byte and history
changes in miniature archive fixtures and ran the direct calls
on two practice tables with untrained weights. Neither the
30M device gate nor a trained rescue has been measured here.
