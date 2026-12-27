# Fixed follow-up after 1,536 epochs

This is a separate development extension of [the previous continuation](CONTINUATION.md).
Locked during the first 147,456-step arm, after seeing zero strict through
141,312. Keep the full 147,456 comparison unchanged. Exercise the same
two 7310 branches for a further 49,152 updates through 196,608 (2,048 epochs)
and then another 49,152 through 245,760 (2,560 epochs). Run both arms
at each budget. These additional steps give time for late changes after
both models first reached perfect practice accuracy. Neither a loss
increase nor an isolated rise shortens a block.

The same 768 original tables repeat with the same continuing seeded
shuffle. Batch eight, FP32, unchanged AdamW state and objective, 800
input positions per update. Each new block adds 39,321,600 positions.
Use the same eight readings at multiples of 6,144, same controls, edits,
criterion and denominator of 48 validation families. Keep the entire
history, every regression and first and sustained crossing. Report
how many high-fit readings precede the crossing, retained strict at
the last two readings per arm, paired exclusive groups and useful
retention per position and second. A zero numerator is a measured zero.
Neither model has access to any extra evaluation labels. Do not inspect
protected data or tune the next block on this panel.

Require the complete verified preceding pair before each block.
Pin every prior aggregate and incoming checkpoint, and recheck
the prior final measurement and split restart before new training.
Use the original RNG, optimizer counters, model hash, next example,
validation and schedule prefix. Check archive size and SHA256 on each
new endpoint. Budget 30 minutes and 400 MB of checkpoint transfer
out per arm plus one input checkpoint read. Preserve partial attempts
at a resource stop. This does not substitute for the multi-seed study,
the separate copy checks or a fresh replication.

## Replay

[Training](../../../../sss_integration/structured_continuation.py) · [Chain verification](../../../../tools/residual/structured_continuation.py) · [Checks](../../../../sss_tests/test_structured_continuation.py)

Use the [same environment](EXTENDED.md) and a new private directory
for each budget. Supply the preceding verified pair, its SHA256 and
that segment's original branch history. Stream the preceding verified
state on descriptor 8 and use a fresh archive sink on descriptor 7.
The example below is for 196,608. For 245,760 give the 196,608 files
as the immediate parents, add `--previous "$PAIR147456"` to the
training command, and pass both earlier reports in increasing order
after `--previous` in the audit command. Reduction requires the
same independent archive receipts as the earlier extension.

```sh
python -BS -m unittest sss_tests.test_structured_continuation sss_tests.test_structured_extension
python -B -m unittest sss_integration.test_structured_continuation
python -Bu -m sss_integration.structured_continuation "$OUT/results/$arm.jsonl" "$arm" "$PAIR147456" "$PIN" "$EARLIER/results/$arm.jsonl" --source-fd 8 --checkpoint-fd 7
# After both branches and archive checks
python -BS -m tools.residual.structured_continuation "$OUT/pair196608.json" --source "$OUT" --earlier "$EARLIER" --previous "$PAIR147456"
```

## 3,072, 3,584 and 4,096 epochs

Further fixed comparison after the taught arm reached 245,760 with
zero strict validation groups, before its full-tuning counterpart.
Finish the locked pair first. Register three more paired horizons
at 294,912, 344,064 and 393,216 updates. Both branches run each
49,152-update block in full, keeping all preceding measurements.
Each arm adds 39,321,600 input positions per block. Keep the same
30-minute and 400 MB limits per arm per block, schedule, exact
state restore, causal and nuisance edits, scoring, software controls
and [crossing rules](../../../../tools/residual/audit_structured_delayed.py).
No stopping on validation, training fit or location. A capacity
interruption remains a separate attempt. Preserve results independently
of the fresh-content comparisons. No selection on these 48 families.

Use the commands above with the next paired endpoint and its immediate
predecessor. For training supply all reports from 147,456 up to but
excluding the immediate predecessor after `--previous`, oldest first.
For the audit include the predecessor as well. For example the
294,912 training arm uses the 245,760 pair, digest and private history
with `--previous "$PAIR147456" "$PAIR196608"`. Its audit adds
`"$PAIR245760"` to that list. Verify the paired aggregate and both
archive seals before each subsequent block. Give additional compute
and wall time from each incremental measurement, including restart
and transfer costs. A development crossing would still need a separate
fresh confirmation.

## 4,608, 5,120 and 5,632 epochs

Register a further 442,368, 491,520 and 540,672 updates per
history as cumulative endpoints. Both 393,216 endpoints had
already finished with zero strict groups at registration. Preserve
the two histories, their original and extended readings, and the
separate [practice interventions](../rebinding/PROTOCOL.md). Never
substitute an intervention for a parent. Complete the intervening
practice comparison before resuming these unchanged histories.

Keep all previous controls and timings, 49,152 updates per block,
eight readings, 30 minutes and 400 MB per arm, full chain audit,
no loss cutoff and no new protected measurements. Each branch adds
117,964,800 input positions across these three blocks. Report paired
turnover, elapsed time and retention at the last two readings of
each block even if a preceding block already met a crossing criterion.
Varying practice and teaching on other seeds remain independent
lines of evidence. A persistent zero here has no implication for
their achievable performance.

### Lower-memory rollback option

The initial 540,672 taught attempts yielded before recording a
reading. The first guard did not identify the resource. On the
second, available host memory fell below its reserve during startup.
Keep both as interruptions. Use the same restart test on both arms,
with an optional second read of the identical, sealed parent instead
of holding an extra rollback snapshot. No changes to training,
scoring, clocks or stopping rules. The second read counts against
split-check time and the same per-arm time limit.

For this option, append `--repeat-parent` to the training command.
On the source descriptor supply two copies of the same checkpoint
in sequence followed by EOF. For a local source, replace the input
redirection with `8< <(cat "$PARENT_PT" "$PARENT_PT")` in Bash.
The runner checks each byte count and digest before decoding.
After one probe update, serialize and decode the split and compare
it in full. Compare the replayed second update with the uninterrupted
reference including all weights, optimizer buffers and RNG states.
Discard the probe state. Restore the original cursor, order and
model from the second frame before any measured training. The
[tests](../../../../sss_integration/test_structured_continuation.py)
compare both branches with the original restart and reject missing,
truncated, altered and oversized rollback frames.

## 6,144, 6,656 and 7,168 epochs

Register subsequent fixed blocks at **589,824, 638,976 and 688,128**
updates. At registration the taught arm had reached 540,672 with
zero complete groups and the matched full-tuning arm was pending.
Finish and audit the preceding pair first. Keep both existing
histories and all prior budgets intact. These are additional
development measurements on the same 48 families, with no new
selection or data. Keep the original crossing rule even if a
reader starts passing individual groups.

Each new block continues both arms for 49,152 updates, adding
39,321,600 positions per arm with the same reading cadence of
6,144. Report original success, losses, gains, strict retention,
support location and all edit controls even after perfect fit.
Measure cost from the unchanged starting point as well as per
block. Include the number of high-fit readings before any later
crossing. Report the time spent in replay, update, evaluation,
saving and archive transfer. Keep resource interruptions visible.

Use the lower-memory rollback option above on both arms. This
amends the original single input read to two verified input reads
of the same parent. The 30-minute and 400 MB output limits remain.
Stream outgoing checkpoint bytes through a bounded buffer.
Record the time awaiting the receiver inside the write time and
avoid adding it twice when transfer overlaps writing. Verify the
archive digest against the local receipt before moving to the
next arm. Archive and service conflicts defer a block without
changing its schedule.

### Restart check after the first full-tuning interruption at 589,824

The taught branch finished. The initial full-tuning attempt yielded
during restart before a reading. The last telemetry sample was
close to the memory reserve, but it preceded the failed check and
does not establish which resource triggered it. Preserve that
attempt and start the same branch again from its verified 540,672
parent. Keep the two parent reads, order, updates, optimizer,
probes, timing boundaries and archive checks unchanged.

For this retry, split only the temporary in-memory snapshot
after the first probe update. Decode the optimizer first, release
its serialized buffer, then serialize and decode the model, cursor
and RNGs without any intervening update. Verify the reassembled
state against the entire live state before continuing. Copy the
uninterrupted reference weights before overwriting them and the
independent AdamW state before replacing it. Collect unreachable
objects between restores. Compare the replayed model, optimizer
and RNGs in full and roll back from the original parent. Use this
check for both arms of later blocks. The saved endpoint format
is unchanged. Report restart cost separately from training.

For an implementation check with PyTorch 2.7.1+cu118 on CPU,
a fresh process on each revision
used 1,844,320 KiB peak resident memory before the change and
1,606,680 KiB afterward. Separating the frames alone gave
1,844,276 KiB. Both changes together reduced the measured peak
by 237,640 KiB. All three runs reproduced the same model digest
after the split. This single CPU fixture does not predict the
available RAM on a shared GPU host. To compare, run the following
in fresh processes on the training tree at `f935b29` and this
revision with the same PyTorch installation. Use only practice.

```sh
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 SSS_RELEASE_GRADS=1
export MALLOC_ARENA_MAX=2 MALLOC_MMAP_THRESHOLD_=131072 MALLOC_TRIM_THRESHOLD_=131072
python -B - <<'PY'
import resource
import torch
from sss.suites.ascii_school.structured_teaching import panels
from sss_integration.structured_continuation import SEED, check_split, optimizer, train
from sss_integration.structured_teaching import Learner, batch
from sss_integration.dnpa_probe import identity
torch.use_deterministic_algorithms(True)
torch.manual_seed(SEED)
entries = [g["original"] for g in panels(24, 24)["practice"]]
net = Learner(True)
net.taught = False
opt = optimizer(net)
batches = [batch(entries[i:i+8], "cpu") for i in (0, 8, 16)]
train(net, opt, batches[0])
print(identity(net))
proof = check_split(net, opt, batches[1:], "cpu")
print(proof, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
assert proof["model"] == identity(net) == "224bf1efc3f99888a02d618530b8e5ffe904e6312aa54561a28db3616f88f911"
PY
```

## 7,680, 8,192 and 8,704 epochs

Register the next three paired endpoints at **737,280, 786,432
and 835,584**. At registration the last verified pair was 589,824
with no complete family in either arm. The next taught arm had
passed 626,688 with zero complete families there. Complete the
previously registered 638,976 and 688,128 pairs first. Validate
both archives, cumulative aggregate, next example, optimizer,
RNG and split before advancing each branch as above.

Each arm continues exactly 49,152 updates per block with 39,321,600
additional positions. Keep all eight probes every 6,144 updates
and both parent reads. The same 30-minute run and 400 MB archive
limits apply separately to each arm. Keep the smaller split check
on both. The teaching objective, order, practice panel, validation
groups, admission rules and controls are unchanged. Preserve
deferred and failed attempts. No stopping for loss or a first
success. The complete three-block extension needs six new
checkpoints of about 366 MB each on verified storage. Stagger
work around the paired BA transfers.

To distinguish a stable level of original accuracy from stable
answers, also total each block's eight adjacent transitions,
including its parent to first reading. Count exact originals
retained, lost and gained and the same three totals for complete
families. Compare correct versus wrong support interventions
and key versus record-order flips over the same eight readings.
These repeated transition counts share examples and adjacent
readings. They do not increase the number of independent families
or modify the primary final-two-reading test.

## Second parent placement at 688,128

Teaching completed. During the first full-tuning restart the
host memory guard yielded at 50 seconds with 15,944,816 kB
available against the 16,000,000 kB reserve. There was no
new reading or endpoint. Keep that attempt intact.

For the retry add `--device-rollback` to `--repeat-parent`.
Keep the initial CPU decode, split test, both archive reads
and both byte and digest checks unchanged. Only the second
verified frame may restore tensors directly to their original
devices. This avoids holding a complete decoded copy of the
device tensors in host RAM alongside the serialized frame at
rollback. It can require more temporary device memory. Keep
the existing allocator cap and separate live memory guards.
An early exit remains an interruption.

Clone the optimizer state before loading it on the same device
so comparison to the decoded state remains independent. Compare
all moments and counters, the model digest and the CPU and GPU
random states. Release the temporary reference before training.
The [test](../../../../sss_integration/test_structured_continuation.py)
rejects an altered rollback before decoding and checks that
the next update matches exactly for both branches with nonempty
AdamW state while leaving the reference unchanged.

Record the implementation difference with the restart costs.
If verified, use this placement for both branches of later
blocks on the same device. No change to the original schedules,
updates, labels, observations or stopping rules.

## Split memory check before another 688,128 retry

A miniature replay on the GPU passed both objectives with
`130900a`. Its subsequent 30M full-tuning restart still yielded
at 46 seconds with 15,953,284 kB available. It produced no new
reading or checkpoint. Preserve both failures. The guard records
do not identify the allocating operation.

For the next attempt, bound temporary optimizer serialization
during the split. Round-trip at most eight parameter entries per
frame, verify group settings every time, then compare the entire
reassembled first-step state with the live learner. Preserve the
uninterrupted second-step moments on their original device until
the restored optimizer owns its first-step buffers. Only then
move the reference moments to host memory and release the old
device buffers. Recheck the entire state after replay, including
both random generators. Keep the same verified parent reads,
device rollback, outer guards, checkpoint format and allocator
limit. Test a missing late entry and changed group settings.

The [30M practice fixture](#restart-check-after-the-first-full-tuning-interruption-at-589824)
reproduced the CPU digest with the previous and revised split.
Peak CPU process RSS in these two checks was 1,606,168 and
1,606,008 KiB. The difference is too small to infer a lower
peak. In fresh GPU processes use seed 7310, the same first
three batches of eight, a fresh 30,451,712-parameter reader
and AdamW. Replace the CPU placements with CUDA, check each
teaching setting separately and compare the split against that
device's uninterrupted update. Both checks passed under PyTorch
2.14.0+cu132 at 799,280,640 bytes peak device allocation and
822,083,584 bytes reserved. The two post-replay model digests
were `0e378c062dda91bcf64d9ed8f62d703da9dd807769dda7c1a6fe7602aca73081`
for answer only and `d8c32b505cb41adacbdc2a4c903c0cead5939298f9311c5a7b85c8d8d8b4ab9c`
for teaching. These are isolated software checks. The actual
continuation still has to load, validate and roll back its own
638,976 checkpoint under the same guards.

## Through 10,752 epochs

Register four further paired endpoints during the taught run
toward 786,432, after the [verified 737,280 pair](FIT7680.md)
had zero complete validation families in both branches at all
132 probes. First finish the 786,432 and 835,584 comparisons.
Continue both histories from their own verified endpoints with
the same two parent reads, split check and rollback. Preserve the
seeded shuffle, RNG, optimizer history, objectives, exposure,
precision and repeated validation panels. Keep the original
crossing criterion, every scheduled reading and every failed
attempt. No stopping for loss, practice fit, location or an
isolated transfer result.

|Verified parent|First new reading|Last reading|Cumulative epochs|
|---:|---:|---:|---:|
|835,584|841,728|884,736|9,216|
|884,736|890,880|933,888|9,728|
|933,888|940,032|983,040|10,240|
|983,040|989,184|1,032,192|10,752|

Each row adds eight readings 6,144 updates apart and 39,321,600
positions per branch. Keep the 30-minute and 400 MB bounds per
arm per row, separate verified archives and the same ordered
chain check before each new row. Budget eight additional
checkpoints. Stagger each bounded run around the BA transfers.

Retain the [transition definitions](FIT7680.md), including the
previous endpoint for the first transition. In addition to the
primary final two readings and cumulative evidence, report the
four blocks as a fixed window. Compare original hits, retention,
losses, gains, correct versus wrong support, order versus key
flips and complete families. Keep first and sustained crossings
and any later regressions. A reversal in one intervention result
does not establish a mechanism or change the schedule. Repeated
exposure supplies no additional independent validation families.
Any sustained transfer still requires fresh confirmation.

### Verification cost for longer histories

Keep the staged 933,888 pair unchanged. Starting with **both**
983,040 arms, stream the expected practice order in the chain
audit. Generate each permutation from the same private instance
of Python's `Random(7310)`. Hash the same flat JSON integer array
one epoch at a time, copying the open hash and shuffle state at
512-epoch boundaries. Recheck every supplied report, checkpoint
identity, prior observation and transition on each invocation.
The cache holds only data derived from the seed and epoch count.
The runner still independently constructs and verifies its own
order. Count audit time inside restore as before.

In one CPU check on the same host, the full 884,736 audit took
33.17 s and peaked at 288,016 KiB with the flat list (`e91021d`).
The streamed audit took 5.69 s and peaked at 49,476 KiB. Both
recovered the [same digest](FIT9216.md) and 156 readings per
arm. These are single observations under concurrent training.
They measure verifier overhead only. Run the following separately
in each revision on Linux from the repository root.

```sh
python -BS - <<'PY'
import resource, time
from tools.residual.structured_continuation import chain, PRIOR
start = time.monotonic()
runs, pin = chain([PRIOR.with_name(f"pair{s}.json") for s in range(147456, 884737, 49152)])
assert pin == "b1f3b01eae69825f0848c247303bd716983185526b34708c8a40e8f379945e26"
print(pin, [len(run["rows"]) for run in runs], time.monotonic()-start,
      resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
PY
```
