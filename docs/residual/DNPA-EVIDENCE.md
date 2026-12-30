# Packet lookup evidence index

[Coherence Lattice experiments CL-01–06](coherence-lattice/README.md) ·
[Phase reset, reversal and interference controls](coherence-lattice/METHOD.md).
These measurements use a fixed reader on public tables. Learned composition and
transfer between 30M checkpoints remain separate questions.

[What the reader learned and what the caller supplied](study-30m/README.md) ·
[All 21 Level 0 skills](study-30m/SKILLS.md) ·
[Fresh counts and fixed-panel retention](study-30m/by-skill.csv) ·
[Measured costs by seed](study-30m/by-seed.csv)

[Seed 7311 at 16 times the original training budget](structured-teaching/delayed/UPDATE-7311.md) · [Learning curve](structured-teaching/delayed/seed-7311.svg)

[Search the 30M comparisons, generators, controls and branch evidence](SEARCH-30M.md)

[How many solved examples help a self-contained lookup?](reader-transfer/paired/substeps/amount-rtx-12288/README.md) · [Context protocol](reader-transfer/paired/substeps/CONTEXT-DEPTH.md) · [Six readers with visible or hidden instructions](reader-transfer/paired/substeps/CONTEXT-CUES.md) · [Frozen read interventions](reader-transfer/paired/substeps/CONTEXT-VALUES.md) · [Following a changed value in nine frozen readers](reader-transfer/paired/substeps/values-rtx-12288/README.md) · [Choosing between two known rules](reader-transfer/paired/substeps/choice-rtx-12288/README.md) · [Independent and shared errors in worked examples](reader-transfer/paired/substeps/noise-rtx-12288/README.md) · [Accuracy and cost with zero to seven worked examples](reader-transfer/paired/substeps/context-budget-12288/README.md) · [Matched questions and interventions](reader-transfer/paired/substeps/interventions-rtx-12288/README.md) · [Aggregate checks](../../tools/residual/reader_context_amount.py)

[Six readers at one million memory examples](episodic-memory/MILLION.md) · [Practice coverage](episodic-memory/ROLES.md) · [Second-call diagnostic](episodic-memory/SECOND-CALL.md) · [Two-field schedules](episodic-memory/FIELD-PRACTICE.md) · [Six field-practice results](episodic-memory/FIELD-RESULTS.md) · [Frozen wording and ID controls](episodic-memory/FIELD-WORDING.md) · [Where each command failed after a wording change](episodic-memory/FIELD-WORDING-RESULTS.md) · [Comparison checks](../../tools/residual/memory_six.py)

[Frozen 30M models with Qwen4 n-gram memory](engram-reuse/README.md) · [Matched practice budgets](engram-reuse/loss.svg) · [Scores and controls](engram-reuse/scores.json)

[Story and dialogue training](structured-teaching/dialogue/README.md) · [Eight schedules](structured-teaching/dialogue/schedules.svg) · [Training curves](structured-teaching/dialogue/retention.svg) · [Audit](../../tools/residual/dialogue_audit.py)

[Execution stacks, practice input checks and separate learning curves](structured-teaching/EXECUTION.md)

[Which skills lasted through 86,016 updates?](learned-composition/DAY-1.md) · [Learned composition plan](learned-composition/PLAN.md) · [Frozen reader register](learned-composition/parents.json) · [Practice and evaluation digests](learned-composition/banks.json) · [Replay checks](../../sss_integration/learned/replay.py)

**Can the answer identify the order of the two reads?** The
[E1 table audit](learned-composition/E1-COLLISIONS.md) found that AB
and BA give the same value on 68 of 576 fresh BA requests. It also
found 254 valid paired edits for checking which operation a reader uses.
The [first native replay](learned-composition/E1-ANCHOR.md) found that
272 of 330 fresh BA errors matched only BB among the other two-step
programs. On 44 edits moving BA alone, 22 answer pairs followed BA
and 18 followed BB. This is one staged reader at 49,152 updates.

**Can a caller use a returned key?** Compare the
[three frozen readers](learned-composition/E2-READERS/README.md)
with the [live two-call and shifted-key controls](learned-composition/E2-SUPPLIED/FINDINGS.md).
The [measurements](learned-composition/E2-SUPPLIED/scores.json)
and [replay instructions](learned-composition/REPRODUCE.md) cover
supplied operations.

**Did the caller learn which operation to request?** In the
[offline controller study](learned-composition/E2-POLICIES/FINDINGS.md),
all three controllers requested AB for every omitted BA original
and both instruction-preserving edits at 9,216 and 12,288 updates
on both development panels. They passed the first answer to the
second call. The [action counts](learned-composition/E2-POLICIES/actions.json)
separate this behavior from a failure to pass the emitted key.
The [retention tables](learned-composition/E2-POLICIES/README.md)
count stopped paths on the same groups. The
[study index](learned-composition/README.md) separates the live
controls from replay of recorded calls. [All 676 letter pairs](learned-composition/ALPHABET-PROPOSAL.md)
is a proposed extension with no training results.

The [live learned calls](learned-composition/E2-ONLINE/FINDINGS.md)
reproduced the offline decisions with ordinary handoffs. The 995,328
reader calls include unchanged and shifted key controls. The [paired counts and costs](learned-composition/E2-ONLINE/scores.json)
include the original supplied controls once. The
[online runner](../../sss_integration/learned/screen.py)
and [comparison audit](../../tools/residual/learned/online.py)
separate a correct ending from a correct path. The
[turnover test](../../sss_tests/test_composition_turnover.py)
checks that a tie can conceal complete replacement of the correct answers.

The [wrong-order check](learned-composition/E2-SHIFT/README.md) predicted
which 68 fresh BA originals would pass and which 44 would pass after
shifting the intermediate key. The [instruction-position test](learned-composition/E2-POSITION/README.md)
found correct conditional choices for all twelve keys in each final
controller when both instruction slots were supplied in order. This
second check ran without reader calls or new training. In the
[paired replay](learned-composition/E2-POSITION-REPLAY/README.md),
pointing to both slots at 12,288 recovered 571–576 strict BA groups
per panel. Pointing to just one slot recovered zero.

The [selection study](learned-composition/E2-SLOT-LEARNING.md) teaches
instruction positions during practice and then withdraws that signal.
The [online verification plan](learned-composition/E2-SLOT-ONLINE.md)
requires unchanged and shifted keys at two checkpoints on each panel.
The [scorer](../../sss_integration/learned/slot_live.py) checks every
call against the frozen reader census. Its [synthetic tests](../../sss_integration/learned/test_slot_live.py)
cover changed actions even when aggregate scores agree. The
[receipt audit](learned-composition/E2-SLOT-VERIFY.md) joins the two
readings for each reader and panel. The
[six live comparisons](learned-composition/E2-SLOT-LIVE/README.md)
found 571–576 retained strict BA groups out of 576 with position
teaching in practice, versus zero with action supervision alone.
Shifting the returned key removed every correct original final
answer. The [public tables](../../tools/residual/learned/slot_live_tables.py)
recompute these comparisons from the [aggregate](learned-composition/E2-SLOT-LIVE/scores.json).
The [paired practice histories](learned-composition/E2-SLOT-PRACTICE/README.md)
show when each controller began solving BA as position feedback faded.
The [replay instructions](learned-composition/E2-SLOT-PRACTICE/REPRODUCE.md)
separate scores from recorded responses and checks with live reader calls.

**Can a supplied loop cross tables?** The [four-operation checks](learned-composition/E3-CONTROLS/README.md)
cover the first episode of each split for each frozen reader.
The [per-pair results](learned-composition/E3-CONTROLS/census.json)
record four failures among 1,728 six-view groups. The
[runner](../../sss_integration/learned/bridge.py) compares the live
calls with a replay of measured reads. The [reader size proposal](learned-composition/E6-DESIGN.md)
defines matched exposure. Its [shared prefix and restart checks](learned-composition/E6-PREFIX.md)
cover parent identity, optimizer state and the source of each field
reader. Only synthetic checks are available for this comparison.

The [full supplied test](learned-composition/E3-SUPPLIED/FINDINGS.md)
extends the same control to all twelve table pairs per panel. It
includes the first episode. Same-table and cross-table programs
each passed 6,890 of 6,912 groups across three readers and two
panels. After a shift of the returned key, all 82,944 second
answers matched the changed target and none matched the original.
The caller specified both instructions. The [16 program counts](learned-composition/E3-SUPPLIED/scores.json)
and [audit tests](../../sss_tests/test_composition_four_online.py)
separate path accuracy from final answers.

**Did balanced practice help on new orders?** For reader 7612, the
[four-operation comparison](learned-composition/E3-7612/FINDINGS.md)
found 718 of 720 fresh groups retained on five common unseen orders
after balanced practice, compared with 491 after concentrated
practice. The [live replay](learned-composition/E3-LIVE-7612/FINDINGS.md)
matched the saved reads. On BA alone the two arms tied at 144 of 144
at the last reading. The balanced arm had reached that score earlier
and retained 24 more groups. The [action audit](learned-composition/E3-7612/MATRIX.md)
covers all sixteen orders. For [reader 7613](learned-composition/E3-7613/FINDINGS.md),
both schedules already solved all 720 shared unseen groups at 3,072
updates on both panels and retained them at subsequent readings.
The [independent 7614 comparison](learned-composition/E3-7614-independent/FINDINGS.md)
also tied at 720/720. Both later pairs used recorded reader responses.
Live verification for 7613 and 7614 remains pending.

The [three-history table and chart](learned-composition/E3-independent/REPLICATION.md)
show why both readings matter. On fresh tables, balanced practice kept
227, 0 and 0 additional groups across the five shared orders in seed
order. For 7612 alone, the final gap was just 48 groups. The concentrated
schedule gained 179 groups between 9,216 and 12,288 updates. Whether
those gains lasted is unknown. [Reproduce the comparison](learned-composition/E3-independent/README.md).

**Can the first result choose the next instruction?** In the
[software controls](learned-composition/KEY-CHOICE.md), hiding the key
and shifting it each gave 1,536/3,072 correct answers. The hidden-key
control solved both sides of zero switches out of 384. The shifted-key
control solved 112. In [24 matched runs](learned-composition/KEY-SELECTION/README.md)
we trained only a small selector. Across
[all 22,176 legal inputs](learned-composition/KEY-SELECTION/FINITE.md), twelve
aligned runs solved the rule at 12,288 updates. Seven still did at
49,152, including every shuffled-feedback control. Only four passed
[every late check](learned-composition/KEY-SELECTION/TIMING/README.md).
[Recorded reader calls](learned-composition/KEY-SELECTION/RECORDED.md)
check a different edit on one frozen reader. See the
[method and reproduction commands](learned-composition/KEY-SELECTION/METHOD.md),
[trainer](../../sss_integration/learned/conditional.py),
[tests](../../sss_integration/learned/test_conditional.py) and
[retention and costs](learned-composition/KEY-SELECTION/DETAIL.md).

[Longer practice before composing reads](reader-transfer/SUBSTEPS.md) · [Practice schedules and fresh tables](../../sss/suites/ascii_school/reader_substeps.py) · [Oracle and order checks](../../sss_tests/test_reader_substeps.py) · [Three packet readers at 12,288 and the gap between external reuse and internal composition](reader-transfer/paired/substeps/README.md) · [Which field is read at 24,576?](reader-transfer/paired/substeps/FIELDS.md) · [Field and retention audit](../../tools/residual/reader_substeps_fields.py) · [Recovery of the three original P4 readers](reader-transfer/paired/substeps/P4.md) · [Longer field practice after the P4 recovery](reader-transfer/SUBSTEPS-FIELDS.md) · [First 3,072 field updates on the original readers](reader-transfer/paired/substeps/P4-FIELDS.md) · [Original readers after 12,288 field updates](reader-transfer/paired/substeps/P4-24576.md) · [Field edits and costs](../../tools/residual/reader_substeps_field_edits.py) · [First retained field gate at 27,648](reader-transfer/paired/substeps/P4-27648.md) · [Field gains and regressions at 30,720](reader-transfer/paired/substeps/P4-30720.md) · [Field recovery and supplied loops at 33,792](reader-transfer/paired/substeps/P4-33792.md) · [Which field gains persisted at 36,864](reader-transfer/paired/substeps/P4-36864.md) · [Field practice at 39,936](reader-transfer/paired/substeps/P4-39936.md) · [Field practice at 43,008](reader-transfer/paired/substeps/P4-43008.md) · [Field practice at 46,080](reader-transfer/paired/substeps/P4-46080.md) · [Field practice at 49,152](reader-transfer/paired/substeps/P4-49152.md) · [Switching to composition after short or long field practice](reader-transfer/SUBSTEPS-FIELD-SWITCH.md) · [First composition reading after shorter field practice](reader-transfer/paired/substeps/SWITCH-24576-27648.md) · [First paired composition results after shorter and longer field practice](reader-transfer/paired/substeps/SWITCH-49152-52224.md) · [Which answers survived two composition blocks](reader-transfer/paired/substeps/SWITCH-6144.md) · [Which familiar programs survived the edits](reader-transfer/paired/substeps/SWITCH-PROGRAMS.md) · [Correct and incorrect responses under key changes and row shuffles](reader-transfer/paired/substeps/SWITCH-EDITS.md) · [What changed after 9,216 composition updates](reader-transfer/paired/substeps/SWITCH-9216.md) · [Composition after 12,288 updates on each field history](reader-transfer/paired/substeps/SWITCH-12288.md) · [Composition after 15,360 updates on each field history](reader-transfer/paired/substeps/SWITCH-15360.md) · [Composition after 18,432 updates on each field history](reader-transfer/paired/substeps/SWITCH-18432.md) · [Composition after 21,504 updates on each field history](reader-transfer/paired/substeps/SWITCH-21504.md) · [Composition after 24,576 updates on each field history](reader-transfer/paired/substeps/SWITCH-24576.md) · [Equal budgets at 55,296 updates](reader-transfer/paired/substeps/TOTAL-55296.md) · [Equal budgets at 61,440 updates](reader-transfer/paired/substeps/TOTAL-61440.md) · [Equal budgets at 67,584 updates](reader-transfer/paired/substeps/TOTAL-67584.md) · [Equal budgets at 73,728 updates](reader-transfer/paired/substeps/TOTAL-73728.md) · [Paired field audit](../../tools/residual/reader_substeps_field_pairs.py)

[Packet and sequence readers on one lookup](reader-transfer/paired/substeps/PAIR.md) · [Matched curves](reader-transfer/paired/substeps/single-read.svg) · [Paired retention checks](../../tools/residual/reader_substeps_paired.py) · [Field choice after 24,576 updates](reader-transfer/paired/substeps/SELECTION.md) · [Paired field audit](../../tools/residual/reader_substeps_selection.py)

[What survives the first composition block?](reader-transfer/paired/substeps/COMPOSITION.md) · [Reading and checkpoint audit](../../tools/residual/reader_substeps_compare.py) · [Rebuild the composition tables](../../tools/residual/reader_substeps_composition.py) · [Three staged packet readers at 49,152 updates](reader-transfer/paired/substeps/STAGED.md) · [Full trajectory checks](../../tools/residual/reader_substeps_trajectories.py) · [Persistent stalls and next diagnostic](reader-transfer/SUBSTEPS-STALLS.md) · [Stall checks](../../tools/residual/reader_substeps_stalls.py) · [Both readers at 36,864](reader-transfer/paired/substeps/SWITCH.md) · [Matched retention and loss at 49,152](reader-transfer/paired/substeps/STAGED-PAIR.md) · [Staged continuation at 61,440](reader-transfer/paired/substeps/EXT-61440.md) · [Staged continuation at 73,728](reader-transfer/paired/substeps/EXT-73728.md) · [Persistence at 86,016](reader-transfer/paired/substeps/EXT-86016.md) · [Persistence at 98,304](reader-transfer/paired/substeps/EXT-98304.md) · [Practice and fresh lookup accuracy through 98,304](reader-transfer/paired/substeps/learning-98304/README.md) · [Practice and fresh losses through 86,016](reader-transfer/paired/substeps/learning-86016/README.md) · [First pass, recovery and loss curves through 73,728](reader-transfer/paired/substeps/learning-73728/README.md) · [Retrospective timing protocol for 61,440–73,728](reader-transfer/paired/substeps/TIMING-61440.md) · [Reordering practice rows and changing the key](reader-transfer/paired/substeps/PROGRAM-73728.md) · [Persistence protocol through 98,304](reader-transfer/SUBSTEPS-PERSISTENCE.md) · [After practice fit through 147,456](reader-transfer/SUBSTEPS-LAG.md) · [Native overlap audit](../../tools/residual/reader_substeps_native_pairs.py) · [Paired composition checks](../../tools/residual/reader_substeps_switch.py) · [Supplying the intermediate key](reader-transfer/paired/substeps/KEYS.md) · [Diagnostic audit](../../tools/residual/reader_substeps_keys.py)

[One stream versus two on direct packet practice](reader-transfer/paired/substeps/DIRECT-TIMING.md) · [Matching total and composition practice separately](reader-transfer/paired/substeps/DIRECT-FIRST.md) · [Paired direct controls](reader-transfer/paired/substeps/DIRECT-PAIR.md) · [Packet readers after 24,576 matched composition updates](reader-transfer/paired/substeps/FIT-PACKET.md) · [Sequence readers after 24,576 matched composition updates](reader-transfer/paired/substeps/FIT-SEQUENCE.md) · [Three packet schedules at 12,288 composition updates](reader-transfer/paired/substeps/EQUAL-C-PACKET.md) · [Three sequence schedules at 12,288 composition updates](reader-transfer/paired/substeps/EQUAL-C-SEQUENCE.md) · [Interleaved packet readers at 12,288](reader-transfer/paired/substeps/INTERLEAVED-FIRST.md) · [Paired interleaved readers and retained value cost](reader-transfer/paired/substeps/INTERLEAVED-PAIR.md) · [Both readers after 24,576 interleaved updates](reader-transfer/paired/substeps/INTERLEAVED-24576.md) · [Packet direct at 36,864](reader-transfer/paired/substeps/DIRECT-PACKET-36864.md) · [Packet staged vs direct at 49,152](reader-transfer/paired/substeps/DIRECT-PACKET-49152.md) · [Sequence direct at 36,864](reader-transfer/paired/substeps/DIRECT-SEQUENCE-36864.md) · [Sequence staged vs direct at 49,152](reader-transfer/paired/substeps/DIRECT-SEQUENCE-49152.md) · [Packet interleaved at 36,864](reader-transfer/paired/substeps/INTERLEAVED-PACKET-36864.md) · [Packet staged vs interleaved at 49,152](reader-transfer/paired/substeps/INTERLEAVED-PACKET-49152.md) · [Sequence interleaved at 36,864](reader-transfer/paired/substeps/INTERLEAVED-SEQUENCE-36864.md) · [Sequence staged vs interleaved at 49,152](reader-transfer/paired/substeps/INTERLEAVED-SEQUENCE-49152.md) · [Timing audit](../../tools/residual/reader_substeps_throughput.py)

[Per-step averaging and invariant structure](reader-transfer/UPDATE-AVERAGING.md) · [Six matched continuations comparing mean gradients with mean AdamW updates](reader-transfer/paired/substeps/AVERAGING-STUDY.md)

**Could the next call use the returned symbol?**
The [matched schedule comparison](reader-transfer/paired/substeps/CALL-WINDOWS.md)
tracks both standalone reads and their use in a chain. At 49,152
updates the interleaved packet readers passed 556, 420 and 512
complete fresh BA paths out of 576 using an external value caller.
Of these, 536, zero and 475 also passed at 36,864. None of the six
interleaved readers retained a complete BA group with both
instructions together.
The [registered continuation](reader-transfer/SUBSTEPS-INTERLEAVED-EXTENSION.md)
tested the same paths at 61,440 and 73,728 updates. The
[practice stream](../../sss/suites/ascii_school/reader_interleaved.py),
[training adapter](../../sss_integration/reader_interleaved.py),
[report verifier](../../tools/residual/reader_interleaved.py) and
[tests](../../sss_tests/test_reader_interleaved.py) use the six
original 49,152 checkpoints.
In the [completed comparison](reader-transfer/paired/substeps/INTERLEAVED-73728.md),
the value caller retained 576, 545 and 559 fresh groups in the final pair
for the three packet readers. In one request they retained 0, 1 and 0.
Only packet 7612 with the value caller kept at least 519 groups on each
panel across all three readings starting at 49,152.
The [replay instructions](reader-transfer/SUBSTEPS-INTERLEAVED-REPLAY.md)
include the [timing audit](../../tools/residual/reader_interleaved_cost.py)
and [retry checks](../../sss_tests/test_reader_interleaved_cost.py).
The [continuation scoring plan](reader-transfer/SUBSTEPS-INTERLEAVED-SCORING.md)
defines the matched retention comparisons.

In the [field-switch audit](reader-transfer/paired/substeps/KEY-EMISSION.md),
3,072 updates after the 49,152 switch, each reader ranked the right row
first and stopped on all 1,152 fresh single reads. None returned a
symbol in the key range when asked for a key. Even with the correct
intermediate key, the unchanged second call would answer just 38, 20
and 45 of 576 BA originals correctly for seeds 7612–7614 respectively.
The [reconstruction](../../tools/residual/reader_key_emission.py)
checks that B visits every A input once per table. This result applies
to separate calls. The [paired tests](../../sss_tests/test_reader_key_emission.py)
also check that the controller study kept those same field readers frozen.
The [within-key replay plan](reader-transfer/SUBSTEPS-KEY-RANK.md)
asks whether the right key outranks the other eleven keys and
whether it still leads to a stopped path. The [six checkpoint identities](../../sss/suites/ascii_school/reader_key_rank.py)
and [control tests](../../sss_tests/test_reader_key_rank.py) are fixed.
The [path verifier](../../tools/residual/reader_key_verify.py)
checks gains and losses on the same starts against private group
memberships before releasing counts. Its [tests](../../sss_tests/test_reader_key_verify.py)
distinguish key identity, stopping and complete paths.
In the [six frozen replays](reader-transfer/paired/substeps/KEY-RANK.md),
restricting the first response to valid keys recovered only 2 of 576
complete fresh BA paths for each reader and zero strict groups after
the switch. Only 7613 beat both key controls on both panels.
The [early replay plan](reader-transfer/SUBSTEPS-SWITCH-EARLY.md)
and [timeline checks](reader-transfer/SUBSTEPS-SWITCH-TIMELINE.md)
separate these endpoint results from the timing of changes between them.
In the [matched early replay](reader-transfer/paired/substeps/SWITCH-EARLY.md),
all three readers still returned legal stopped keys on every original
after eight updates. On [fresh key edits](reader-transfer/paired/substeps/SWITCH-PAIRS.md)
only 12, 60 and 52 of 96 pairs had both paths correct.
The [frozen output exchange](reader-transfer/SUBSTEPS-OUTPUT.md)
and [two directions of substitution](reader-transfer/SUBSTEPS-OUTPUT-CONTRASTS.md)
test the final normalization and output weights separately from the reader body.
With the later body, the earlier output recovered [zero fresh
paths](reader-transfer/paired/substeps/OUTPUT.md) in every seed.
The [five matched loss forks](reader-transfer/SUBSTEPS-SIGNAL.md)
test the first 128 updates. The [schedule](../../sss/suites/ascii_school/reader_signal.py),
[verifier](../../tools/residual/reader_signal.py) and [negative tests](../../sss_tests/test_reader_signal_verify.py)
bind the comparison to the original practice draws and replay.
The [reproduction commands](reader-transfer/SUBSTEPS-SIGNAL-REPLAY.md)
include the observed target coincidences before training. The
[contrast rules](reader-transfer/SUBSTEPS-SIGNAL-CONTRASTS.md)
separate losses on the two-call test from gains on familiar native prompts.
In the [measured forks](reader-transfer/paired/substeps/SIGNAL.md)
the answer-only lesson retained 47, 74 and 90 of 96 complete fresh
paths at +8. With correct route supervision, the top B row was
still right on all 96 starts per reader and panel at +128, yet only
one fresh path succeeded across the two correctly routed forks.
The [AdamW controls](reader-transfer/SUBSTEPS-COAST.md) separate
inherited moments, decay and new answer gradients. The
[replay checks](reader-transfer/SUBSTEPS-COAST-REPLAY.md) and
[paired contrasts](reader-transfer/SUBSTEPS-COAST-CONTRASTS.md)
specify how to check the exposure clocks and measure the effects
on both the external caller and familiar prompts.
After eight updates, [resetting both moments and the clock](reader-transfer/paired/substeps/COAST.md)
cost 10–39 complete paths per 96 starts relative to carrying the
original AdamW state. With zero current gradients, inherited moments
alone cost 7612 fourteen fresh paths relative to decay alone.
The other two readers tied that control. The
[practice timing experiment](reader-transfer/SUBSTEPS-PREVENTION.md)
keeps the inherited state. Its [replay checks](reader-transfer/SUBSTEPS-PREVENTION-REPLAY.md)
and [history definitions](reader-transfer/SUBSTEPS-PREVENTION-TIMELINE.md)
separate uninterrupted success from recovery after an observed failure.
On [paired edits after rehearsal](reader-transfer/paired/substeps/PREVENTION-PAIRS.md),
late target practice passed 390 of 2,880 comparisons at +32. Supplying
the correct handoff still left 1,930 failures. By +128 none of the
five schedules passed both paths on a changed key or row shuffle.
The [SUSTAIN protocol](reader-transfer/SUBSTEPS-SUSTAIN.md) extends
the reminders to 3,072 updates and then withdraws them for 3,072.
Its [replay instructions](reader-transfer/SUBSTEPS-SUSTAIN-REPLAY.md)
and [history tables](reader-transfer/SUBSTEPS-SUSTAIN-TIMELINE.md)
distinguish a reader answering a single combined prompt from an
external caller passing the reader's first answer into a second call.
The [results](reader-transfer/paired/substeps/SUSTAIN.md) and
[practice and edit checks](reader-transfer/paired/substeps/SUSTAIN-CONTROLS.md)
found at most 26/96 correct for any familiar practice program at any
reading. At withdrawal, targeted readers completed 87–96 of 96 fresh
two-call paths but only 7–9 combined BA originals. Neither interface
retained any strict BA successes at +6,144.

**Can we rescue the same question without another update?**
Six [frozen packet readers](reader-transfer/paired/substeps/RELABEL.md)
passed 0–3 of 576 complete B → A groups under the original names.
A caller exchanged A and B in each BA request and **every row**
of its table. The correct rows, order and answer stayed fixed.
The readers now passed 421–567 groups. On the earlier schedule,
reader 7612 went from 0 to 555 on fresh tables. See the
[paired changes](reader-transfer/paired/substeps/relabel-changes.csv)
and [row locations](reader-transfer/paired/substeps/relabel-locations-fresh.svg).
The [reverse change](reader-transfer/paired/substeps/relabel-groups-fresh.svg)
hurt the familiar A → B operation. The
[one-sided controls](reader-transfer/paired/substeps/relabel-edits.csv)
ask different questions. The caller chose when to rename. These
observations establish successful answers with help. They leave
independent transfer and the internal mechanism open.

**Can longer practice make the caller unnecessary?**
[REHEARSE](reader-transfer/SUBSTEPS-REHEARSE.md) compares three uses
of the same extra practice budget on each of three 30M readers.
It schedules 24,576 combined updates with reminders and 3,072 more
after withdrawal. BA remains absent from combined practice.
The [decision rules](reader-transfer/SUBSTEPS-REHEARSE-GATES.md)
and [measurement guide](reader-transfer/SUBSTEPS-REHEARSE-TIMELINE.md)
separate familiar learning, two calls, one prompt and a caller
that changes the names. These checks use 96 starts per program
per development panel, a smaller sample than RELABEL.

**Did stopping the reminders cause the loss?**
[KEEP](reader-transfer/paired/substeps/KEEP.md) replayed the
[original withdrawal](reader-transfer/paired/substeps/REHEARSE.md)
before continuing reminders from the same nine saved states.
Of 187 strict fresh two-call groups initially correct under Target,
123 passed every reading with reminders and zero did without them.
With a single prompt, no strict fresh Target group passed at the
fork. Just one passed at both late checks with reminders. The
[paired decisions](reader-transfer/paired/substeps/keep-gates.csv)
separate continuous retention from current performance.

**Could confidence pick a better spelling?**
[PREFER](reader-transfer/paired/substeps/PREFER.md) tried both spellings
on 18 frozen rehearsal states. For Target, choosing the more probable
reply improved BA over the original prompt and the opposite choice at
both checkpoints across all seeds and panels. Only one of the 36
[comparisons](reader-transfer/paired/substeps/prefer-decisions.csv)
beat every matched shift of the choices. All 36 showed a familiar cost.
The caller paid for both decodes.

**Can the caller reuse a field across changes of instruction?**
[RECODE](reader-transfer/paired/substeps/RECODE.md) tried six ways
to link two calls on those same frozen states. Choosing fields by
operation improved strict BA over the matching fixed pair for Swap
in all six seed and panel comparisons at 73,728, then four at 76,800.
No rule met the [reuse criterion](reader-transfer/paired/substeps/recode-reuse.csv).
The caller supplied both the rule and a conversion specific to these tables.

**Did fresh answers improve when both correct rows already ranked first?**
In the [replay from 61,440 to 73,728 updates](reader-transfer/paired/substeps/timing-61440/README.md),
seed 7614 gained 673 fresh stopped answers and lost 76 between
71,808 and 72,192 updates. Both correct rows already ranked first and
remained there on at least 585 of those gains. Over the whole replay,
7613 improved on practice while losing 32 fresh answers on balance.
The [audit](../../tools/residual/reader_interval.py) checks the 33
readings per seed. The [replay protocol](reader-transfer/paired/substeps/TIMING-61440.md)
anchors each trajectory at four historical model fingerprints.
These retrospective observations cannot establish that the reader
used the locations to compute its answers.

**Does more practice close the gap on fresh tables?** At
[122,880 updates](reader-transfer/paired/substeps/LAG-122880.md)
all three staged readers exceeded 99% on familiar practice requests.
Only two exceeded 90% on fresh originals. The third answered 2,292
practice originals correctly but just 363 original and reordered
pairs out of 2,304. The [paired tables](reader-transfer/paired/substeps/LAG-122880-TABLES.md)
separate location, edits and retention. The [lag protocol](reader-transfer/SUBSTEPS-LAG.md)
keeps the first practice fit fixed through 147,456.

**Did the delayed rise arrive by the fixed endpoint?** In the
[147,456 results](reader-transfer/paired/substeps/LAG-147456.md),
the one reader with low fresh accuracy at first fit ended at
179 of 1,728 fresh familiar originals. The other two were already
high at first fit. No reader retained a complete BA group across
the final two readings. The [full tables](reader-transfer/paired/substeps/LAG-147456-TABLES.md)
and [loss comparison](reader-transfer/paired/substeps/lag-loss-147456/changes.csv)
show losses as well as gains. A [separate analysis of practice
order](reader-transfer/paired/substeps/order-windows/README.md)
compares early signals between rotations at fixed budgets.

**Did improved location reach the answer?** The
[paired location and answer counts](reader-transfer/paired/substeps/LAG-LINK.md)
for reader 7613 rose in both forecast panels. On fresh tables the
reader still missed 236 of 276 requests with both rows located.
The next interval reversed the gain in joint successes.

**Could transfer arrive later?** The [next fixed comparison](reader-transfer/SUBSTEPS-LONGER.md)
continues the same three original readers through 196,608 and 245,760
updates after the practice-order study. The [replay instructions](reader-transfer/SUBSTEPS-LONGER-REPLAY.md)
identify the parent checks and split-run tests. At
[196,608 updates](reader-transfer/paired/substeps/LONGER-196608.md),
7613 reached 193 of 1,728 on fresh familiar requests and 2,300 of
2,304 on practice. None of the readers retained a strict BA group
across the final two readings of that block. At
[245,760 updates](reader-transfer/paired/substeps/LONGER-245760.md),
7613 reached 208 fresh and 2,303 practice answers. The delayed rise
remained unobserved. Across all eight added intervals per reader,
no fresh BA group passed all six views at consecutive readings.

**Which differences survive the same practice order?** The
[registered comparison](reader-transfer/SUBSTEPS-ORDER.md) uses
[three frozen references](reader-transfer/paired/substeps/ORDER-REFERENCES.md).
It separates [single reads at 12,288](reader-transfer/paired/substeps/ORDER-12288.md)
from [field choice at 24,576](reader-transfer/paired/substeps/ORDER-24576.md).
Rebuild the [single-read](../../tools/residual/reader_substeps_order_prefix.py)
and [field](../../tools/residual/reader_substeps_order_fields.py) tables separately.
At [36,864 updates](reader-transfer/paired/substeps/ORDER-36864.md),
rotating intact batches helped two readers and hurt one on familiar
requests using their original streams. The [full tables](reader-transfer/paired/substeps/ORDER-36864-TABLES.md)
separate unpracticed BA, earlier skill losses and costs. The
[grid audit](../../tools/residual/reader_substeps_order_grid.py) checks all 15 histories.
At [49,152 updates](reader-transfer/paired/substeps/ORDER-49152.md)
seven histories met the two-reading familiar acquisition rule.
None retained a strict fresh BA success across both readings.
The [paired comparisons](reader-transfer/paired/substeps/ORDER-49152-PAIRS.md)
and [turnover audit](../../tools/residual/reader_substeps_order_turnover.py)
separate differences between schedules from losses during training.
The [continuation plan](reader-transfer/SUBSTEPS-ORDER-RETENTION.md)
tracks identical groups from 49,152 through two further blocks.
At [61,440](reader-transfer/paired/substeps/ORDER-61440.md) the strongest
rotation kept three of its 283 strict fresh BA successes. No other
history kept one. At [73,728](reader-transfer/paired/substeps/ORDER-73728.md)
one of 389 fresh successes and none of 366 validation successes from
49,152 survived both further readings. The [location forecast](reader-transfer/SUBSTEPS-ORDER-LINK.md)
held for both panels of the specified reader. A separate [practice layout comparison](reader-transfer/SUBSTEPS-ROW-ORDER.md)
changes record positions within each table while preserving the batch schedule.
The [branch replay instructions](reader-transfer/SUBSTEPS-ROW-REPLAY.md)
bind each arrangement to the same minibatches and 147,456-update checkpoint.
At [172,032 updates](reader-transfer/paired/substeps/ROW-172032.md)
varying the layout each pass improved fresh familiar reorder pairs by
48, 916 and 59 over one fixed rearrangement. Fresh BA exact counts
changed by −22, −27 and +5. At [196,608 updates](reader-transfer/paired/substeps/ROW-196608.md)
the fresh reorder differences were +20, +607 and −410. Two readers
improved at both decisive readings. The third regressed on both panels.
Of its [458 fewer correct fresh pairs](reader-transfer/paired/substeps/ROW-LOSS.md)
between the last two readings, 433 came from more errors on the
original questions and 25 from failures confined to the reordered view.
The [same first lookup](reader-transfer/paired/substeps/ROW-FIRST.md)
failed on all 576 fresh BB to BA changes for varying reader 7613,
even though the trace head kept the right first row on 466 pairs.
For [at least 493 and 470 of 576 starts](reader-transfer/paired/substeps/ROW-CALLS.md)
on varying readers 7612 and 7613, both standalone B answers passed at
24,576 and failed at 196,608. Those same starts still passed BB on the
original, changed key and reordered table but failed BA. The overlap
remains unresolved on 7614.
A [separate check across both readings](reader-transfer/paired/substeps/ROW-THREE-VIEWS.md)
bounds how many of the same groups survived a key change and reordering.
The [retained gains analysis](reader-transfer/paired/substeps/RETAINED-GAINS.md)
counts only six-view groups missed at the shared checkpoint. Across
the three seeds, 622–682 such fresh familiar gains lasted with varying
layouts and 64–189 with fixed layouts at the interim readings.
At the [final readings](reader-transfer/paired/substeps/RETAINED-GAINS-196608.md)
the corresponding bounds were 543–805 and 45–409. Without seed 7613
the sign is unresolved. The [recovery protocol](reader-transfer/SUBSTEPS-ROW-RECOVERY.md)
separates a return to earlier accuracy from overtaking a fixed control.
At [221,184 updates](reader-transfer/paired/substeps/ROW-221184.md)
varying reader 7614 had regained 450 of the 458 net losses on familiar
reorder pairs. At least 426 of the same starts passed before the drop,
failed at 196,608 and passed at both interim readings. The three varying
readers retained zero fresh BA groups. On the
[direct key prompt](reader-transfer/paired/substeps/ROW-LINK-221184.md)
all nine histories had zero correct standalone key symbols. Varying
7613 ranked all 1,152 requested rows correctly on that prompt.
For fixed 7613, at least [42 of 576 BA originals](reader-transfer/paired/substeps/ROW-LINK-221184.md#did-native-ba-ever-work-where-both-separate-calls-failed)
passed despite both independent value calls missing, even when the
second call was scored at the correct key. The corresponding lower
bound on strict successes is zero.

At [233,472 and 245,760](reader-transfer/paired/substeps/ROW-245760.md)
varying layouts beat fixed layouts on all six fresh familiar reorder
comparisons. One validation comparison regressed. Varying 7614
recovered 457 of the 458 lost pairs in aggregate, missing its own
reference by one. At the last reading the varying readers retained
1,619 strict familiar groups and zero BA groups. Fixed readers kept
1,166 and four. On the [same frozen readers](reader-transfer/paired/substeps/ROW-LINK-245760.md)
one standalone key was correct across the nine histories. No direct
key led to a correct BA final. At least 77 of 576 fixed 7613 starts
passed native BA despite both separate value calls failing.
The [familiar edit analysis](reader-transfer/paired/substeps/FAMILIAR-EDITS.md)
shows why withholding BA also affects the familiar six-view score.
Of 530 retained familiar groups for varying 7612, between 526 and
530 came from AB. AA and BB each require a correct BA edit.

The [frozen route exchange](reader-transfer/SUBSTEPS-ROUTE-EXCHANGE.md)
tests whether borrowing only BB's first attention weights helps BA
at the same checkpoint. The [replay procedure](reader-transfer/SUBSTEPS-ROUTE-REPLAY.md)
keeps the correct and wrong location controls separate from free reads.
In the [18 frozen comparisons](reader-transfer/paired/substeps/ROW-EXCHANGE.md),
only 7613 passed, in five of its six checkpoints. For varying 7613
at 245,760 this change raised stopped fresh BA originals from 16
to 402 of 576. With the same intervention and the true intermediate
key supplied, the three varying readers ranked the correct second
row on 1, 574 and 0 BA starts. All three ranked it correctly on
every familiar start. Supplying a key still leaves a choice of
two operations.
The [paired intervention bounds](reader-transfer/paired/substeps/COMBINED-READS.md)
identify at least 90 fresh and 62 validation groups on varying
7613 at 196,608 that passed with both changes and missed under all
five alternatives. At 245,760 the lower bound was zero on each panel.
The available overlaps cannot establish whether that effect persisted.

The [operation diagnostic](reader-transfer/SUBSTEPS-OPERATION.md)
will compare the requested operation with its opposite at the same
key and with all twelve keys available. The [mask tests](../../sss_tests/test_reader_operation.py)
and [verification code](../../tools/residual/reader_operation.py)
cover the design. The [replay adapter](../../sss_integration/reader_operation.py)
and [practice fixtures](../../sss_tests/test_reader_operation_torch.py) check
shared cells against the earlier exchange. No operation-filter results
are claimed here.

The [trace visibility test](reader-transfer/TRACE-VISIBILITY.md) checks
which rows can respond to an earlier read. Its
[controlled cases](../../sss/suites/ascii_school/reader_visibility.py)
and [forward checks](../../sss_integration/test_reader_visibility.py)
test information access without measuring trained accuracy.

In the [prompt interaction check](reader-transfer/TRACE-LINK.md),
all 26 first-record edits changed the second-row score margin at
both tested blocks. None reversed the row ranking. In the BA
gradient check, detaching the prompt cut the path back to the
first record. Swapping prompts moved that path to the other example.
The [scorer](../../sss_integration/reader_trace_link.py) and
[tests](../../sss_integration/test_reader_trace_link.py) use
an untrained reader. Whether training can exploit the path remains open.
A [one-batch optimizer check](reader-transfer/TRACE-CREDIT.md) found
that cutting this path changed the actual step despite identical losses.
An incorrect prompt association also moved the update substantially.

[First 24 two-step runs with BA omitted from practice](reader-transfer/paired/ORDERED.md) · [All 24 continuations through 49,152 updates](reader-transfer/BA-LONG.md) · [Which familiar groups require BA?](reader-transfer/paired/BA-VIEWS.md) · [First read, second read and answer use](reader-transfer/paired/BA-DIAGNOSTIC.md) · [Offline intermediate-key test](reader-transfer/BA-BRIDGE.md) · [First three pairs at 12,288 updates](reader-transfer/paired/BA12288.md) · [Next three pairs and where the second read fails](reader-transfer/paired/BA12288-4.md) · [18 histories and the constant-answer control](reader-transfer/paired/BA12288-6.md) · [All 24 at 12,288 and the paired retention test](reader-transfer/paired/BA12288-8.md) · [Does the second instruction disrupt the first lookup?](reader-transfer/paired/BA-FIRST.md) · [Supplied-key bounds from one-step responses](reader-transfer/paired/BA-ACCESS.md) · [First three pairs at 24,576 and the missing second row](reader-transfer/paired/BA24576-2.md) · [Familiar instruction changes separated from BA edits](reader-transfer/paired/BA-INSTRUCTIONS.md) · [12 histories at 24,576 and the BA stop failure](reader-transfer/paired/BA24576-4.md) · [18 histories and a lost familiar success](reader-transfer/paired/BA24576-6.md) · [Separating answer symbols and generated stops](reader-transfer/BA-SYMBOLS.md) · [All 24 at 24,576 and paired changes in key use and reordering](reader-transfer/paired/BA24576-8.md) · [First six at 36,864 and the cost of reordering](reader-transfer/paired/BA36864-2.md) · [12 histories at 36,864 and the return of correct stops without BA answers](reader-transfer/paired/BA36864-4.md) · [18 histories at 36,864 and gains under shifted hints](reader-transfer/paired/BA36864-6.md) · [All 24 at 36,864 and four familiar groups retained](reader-transfer/paired/BA36864-8.md) · [Where better rankings diverge from correct answers](reader-transfer/paired/BA-LOCATION-EDITS.md) · [First six at 49,152 and the gap between key changes and row permutations](reader-transfer/paired/BA49152-2.md) · [Twelve histories at 49,152 and the missing second row](reader-transfer/paired/BA49152-4.md) · [Eighteen histories at 49,152 and unstable first-row selection](reader-transfer/paired/BA49152-6.md) · [All 24 histories at 49,152, retention and cost](reader-transfer/paired/BA49152-8.md)

[All 30 address runs and paired contrasts](reader-transfer/paired/ADDRESS-RESULTS.md) · [Learning curves](reader-transfer/paired/address.svg) · [All 22 linear probes](reader-transfer/paired/DECODING.md#tenth-rotation)

[Sixteen successive requests on a changing cache](reader-transfer/paired/HISTORY.md) · [Selective record rewrites](reader-transfer/paired/REFRESH.md) · [Two-address results](reader-transfer/paired/RETARGET.md) · [Limited-write outcomes](reader-transfer/paired/WRITE-BUDGET.md) · [Grouping outcomes](reader-transfer/paired/COORDINATION.md) · [Coordinating reruns across related requests](reader-transfer/COORDINATION.md) · [Limited second writes](reader-transfer/WRITE-BUDGET.md) · [Clearing the previous value](reader-transfer/paired/ERASURE.md) · [Repeated changes to one cache](reader-transfer/STREAM.md) · [Two sparse writes on a saved cache](reader-transfer/paired/CACHE.md) · [Renewing cached keys and values](reader-transfer/CACHE.md) · [Erasing versus rewriting](reader-transfer/ERASURE.md) · [Choosing two addresses on new tables](reader-transfer/RETARGET.md) · [Removal, adaptation and restoration on four readers](reader-transfer/paired/RECOVERY.md) · [Read removal and recovery design](reader-transfer/RECOVERY.md) · [Fixed-weight results](reader-transfer/paired/COMPENSATION.md) · [Fixed-weight test after adaptation](reader-transfer/COMPENSATION.md)

[Crossing requests and stored values](reader-transfer/paired/CROSSING.md) · [First six changes of practice order](reader-transfer/paired/FACTORS.md) · [Initialization and order design](reader-transfer/FACTORS.md) · [Joint evidence across read windows](reader-transfer/paired/WINDOWS.md) · [Crossed request design](reader-transfer/CROSSING.md) · [Command reversal and identical practice](reader-transfer/paired/DEPENDENCE.md) · [Learning to combine commands](reader-transfer/paired/COMMANDS.md) · [Fresh four-call substitutions](reader-transfer/paired/FANOUT-FRESH.md) · [Overlapping reader dependencies](reader-transfer/paired/FANOUT.md) · [Weight and value exchange](reader-transfer/paired/BINDING.md) · [Linear access in frozen readers](reader-transfer/paired/DECODING.md) · [Address replication](reader-transfer/paired/ADDRESS.md) · [Native row credit and retention](reader-transfer/paired/CREDIT.md) · [Removal, exchange and field results](reader-transfer/paired/INTERVENTIONS.md) · [All 36 frozen substitutions](reader-transfer/paired/RELAY.md) · [Frozen reader substitution design](reader-transfer/RELAY.md) · [All eight composition runs](reader-transfer/paired/COMPOSE.md) · [Address and value replication design](reader-transfer/ADDRESS.md) · [Within-record field test](reader-transfer/FIELD.md) · [Single read exchange](reader-transfer/EXCHANGE.md) · [All answer-depth results](reader-transfer/paired/DEPTH.md) · [Ordered read credit](reader-transfer/COMPOSITION-CREDIT.md) · [Frozen decoding design](reader-transfer/DECODING.md) · [Extended label controls](reader-transfer/DEPTH.md) · [Credit depth and native row design](reader-transfer/CREDIT.md) · [Nine prompt exchanges](reader-transfer/paired/RESIDUAL.md) · [Answer-state exchange design](reader-transfer/RESIDUAL.md) · [Nine frozen composition assessments](reader-transfer/paired/CHAIN.md) · [Learning two operations](reader-transfer/COMPOSE.md) · [Frozen repeated lookups](reader-transfer/CHAIN.md) · [Second grounding rotation](reader-transfer/paired/GROUNDING.md#second-rotation) · [First six grounding runs](reader-transfer/paired/GROUNDING.md) · [Second-pass follow-up](reader-transfer/paired/READBACK.md#second-rotation) · [Mixed follow-up](reader-transfer/paired/MIXED.md#second-rotation) · [Mixed-content competition](reader-transfer/paired/MIXED.md) · [Early and late read results](reader-transfer/paired/LAYERS.md) · [Read timing design](reader-transfer/LAYERS.md) · [Frozen second-pass results](reader-transfer/paired/READBACK.md) · [Second-pass design](reader-transfer/READBACK.md) · [Copy grounding validation](reader-transfer/paired/PORTS.md) · [Paired reader results](reader-transfer/paired/README.md) · [Frozen symbol diagnostics](reader-transfer/paired/INTERFACE.md) · [Copy grounding protocol](reader-transfer/PORTS.md) · [Explicit reader transfer and switched instructions](reader-transfer/README.md) · [Protocol](reader-transfer/PROTOCOL.md) · [Generator and oracle](../../sss/suites/ascii_school/reader_transfer.py) · [Measurements](reader-transfer/smoke.jsonl) · [Audit](../../tools/residual/reader_evidence.py)

[Fresh structured replication](structured-teaching/replication/README.md) · [Paired measures](structured-teaching/replication/summary.json) · [Replay audit](../../tools/residual/audit_structured_replication.py)

[First matched curricula and three new-stream failures](structured-teaching/delayed/README.md#third-block-and-the-first-curriculum-pairs) · [Second block and matched 7312 comparison](structured-teaching/delayed/README.md#second-block-at-12288) · [First three fresh endpoints](structured-teaching/delayed/README.md#first-three-long-endpoints) · [Curves](structured-teaching/delayed/wave.jsonl) · [Fresh continuation assessment design](structured-teaching/delayed/CONFIRMATION.md) · [Teaching switch and never-taught baseline](structured-teaching/switch/README.md) · [Readout tests](../../sss_integration/test_structured_switch.py)

[Round 32 matched credit, free lookup and session lessons](t3-r32/README.md) · [Aggregation](../../tools/residual/t3_round32.py) · [Tests](../../sss_tests/test_t3_round32_evidence.py)

[Fresh transfer and eight linked calls](structured-teaching/rebinding/TRANSFER-RESULTS.md) · [All eight matched practice interventions](structured-teaching/rebinding/JOINT.md) · [Recoding at fixed locations](structured-teaching/rebinding/RECODING.md) · [Six curves](structured-teaching/rebinding/forks6.svg) · [Shuffling after memorization](structured-teaching/rebinding/README.md) · [Matched curves](structured-teaching/rebinding/forks4.svg) · [Practice order and content interventions](structured-teaching/rebinding/PROTOCOL.md) · [Independent single and repeated calls](structured-teaching/rebinding/TRANSFER.md) · [Requested row versus distractor swaps](structured-teaching/rebinding/POSITION.md) · [Three-seed layout design from scratch](structured-teaching/rebinding/START.md)

[Which post-fit response flips preserve a correct pair?](structured-teaching/post-fit/EDIT-RETENTION.md)

[Four blocks complete at 1,032,192 updates](structured-teaching/post-fit/FIT10752.md) · [Post-fit through 983,040 and the reversal with supplied support](structured-teaching/post-fit/FIT10240.md) · [Post-fit through 933,888 and the zero overlap after forcing support](structured-teaching/post-fit/FIT9728.md) · [Post-fit through 884,736 and the first of four blocks](structured-teaching/post-fit/FIT9216.md) · [Post-fit through 835,584 and forced-row turnover](structured-teaching/post-fit/FIT8704.md) · [Post-fit through 786,432 and response fragility after reordering](structured-teaching/post-fit/FIT8192.md) · [Post-fit through 737,280](structured-teaching/post-fit/FIT7680.md) · [Post-fit through 688,128](structured-teaching/post-fit/FIT7168.md) · [Twelve paired blocks after 98,304](structured-teaching/post-fit/curve688128.svg) · [Post-fit through 638,976](structured-teaching/post-fit/FIT6656.md) · [Post-fit through 589,824](structured-teaching/post-fit/FIT6144.md) · [Post-fit through 540,672](structured-teaching/post-fit/FIT5632.md) · [Post-fit through 491,520](structured-teaching/post-fit/FIT5120.md) · [Post-fit through 442,368](structured-teaching/post-fit/FIT4608.md) · [Post-fit through 393,216](structured-teaching/post-fit/FIT4096.md) · [Post-fit through 344,064](structured-teaching/post-fit/FIT3584.md) · [Post-fit through 294,912](structured-teaching/post-fit/FIT3072.md) · [Post-fit through 245,760](structured-teaching/post-fit/FIT2560.md) · [Post-fit through 196,608](structured-teaching/post-fit/EPOCHS.md) · [Post-fit through 147,456](structured-teaching/post-fit/CONTINUED.md) · [Fixed extension design](structured-teaching/post-fit/BLOCKS.md) · [Post-fit through 98,304](structured-teaching/post-fit/EXTENDED.md) · [Continuation to 147,456 design](structured-teaching/post-fit/CONTINUATION.md) · [Post-fit through 49,152](structured-teaching/post-fit/README.md) · [Post-fit audit](../../tools/residual/structured_postfit.py) · [Continued teaching and full fine-tuning](structured-teaching/full-tuning/README.md) · [Learning curves](structured-teaching/full-tuning/learning.svg) · [Audit](../../tools/residual/audit_structured_delayed.py)

[Long structured training and paired copy controls](structured-teaching/delayed/README.md) · [Protocol](structured-teaching/delayed/PROTOCOL.md) · [Fine-tuning forks](structured-teaching/delayed/FORKS.md) · [Tests](../../sss_tests/test_structured_horizon.py)

[Same-checkpoint location and neural use](structured-teaching/locator/README.md) · [Replay](../../sss_integration/structured_locator.py) · [Checks](../../sss_tests/test_structured_locator.py) · [Audit](../../tools/residual/audit_structured_locator.py)

[Matched 30.45M structured teaching smoke](structured-teaching/README.md) · [Generator](../../sss/suites/ascii_school/structured_teaching.py) · [Tests](../../sss_integration/test_structured_teaching.py) · [Audit](../../tools/residual/structured_smoke.py)

[V13 matched access](dnpa-v13/README.md) · [Protocol](../../sss/suites/ascii_school/dnpa_quota.py) · [Generator and oracle](../../sss/suites/ascii_school/dnpa_share.py) · [Tests](../../sss_integration/test_dnpa_quota.py) · [Audit](../../tools/residual/audit_dnpa_v13.py)

[V12 early access and free sharing](dnpa-v12/README.md) · [Protocol](../../sss/suites/ascii_school/dnpa_exposure.py) · [Generator and oracle](../../sss/suites/ascii_school/dnpa_share.py) · [Tests](../../sss_integration/test_dnpa_exposure.py) · [Audit](../../tools/residual/audit_dnpa_v12.py)

[V11 learning when to share](dnpa-v11/README.md) · [Generator and oracle](../../sss/suites/ascii_school/dnpa_share.py) · [Tests](../../sss_integration/test_dnpa_share.py) · [Audit](../../tools/residual/audit_dnpa_v11.py)

[V10 reader interference](dnpa-v10/README.md) · [Generator and oracle](../../sss/suites/ascii_school/dnpa_interference.py) · [Tests](../../sss_integration/test_dnpa_interference.py) · [Audit](../../tools/residual/audit_dnpa_v10.py)

[V9 overlapping reader requests](dnpa-v9/README.md) · [Generator and oracle](../../sss/suites/ascii_school/dnpa_compose.py) · [Tests](../../sss_integration/test_dnpa_compose.py) · [Audit](../../tools/residual/audit_dnpa_v9.py)

[V8 follow-up on AdamW movements and representation drift](dnpa-v8-drift/README.md) · [Replay tests](../../sss_integration/test_dnpa_memory_drift.py)

[V8 packet retention through 64 steps](dnpa-v8/README.md) · [Generator and oracle](../../sss/suites/ascii_school/dnpa_binding.py) · [Tests](../../sss_integration/test_dnpa_memory.py) · [Audit](../../tools/residual/audit_dnpa_v8.py)

[Recurrent credit through 64 steps, arithmetic fixture](dnpa-chunks/README.md) · [Tests](../../sss_integration/test_dnpa_chunks.py) · [Measurements](dnpa-chunks/metrics.jsonl)

[Paired equality controls](t3-equal-v1/README.md) · [Scorer](../../sss/evidence_controls.py) · [Tests](../../sss_tests/test_evidence_controls.py) · [Audit](../../tools/residual/audit_equality_controls.py)

[30.48M K2 follow-up and causal replay](t3-k2/README.md) · [Receipts](t3-k2/k2.json) · [Audit](../../tools/residual/audit_t3_middle.py)

[30.48M three-pass scratch comparison and free lookup](t3-lookup-v1/README.md) · [Generator](../../sss/suites/ascii_school/t3_lookup.py) · [Oracle tests](../../sss_tests/test_t3_lookup.py) · [Audit](../../tools/residual/audit_t3_lookup.py)

[V7 forecasting delayed reader use](dnpa-v7/README.md) · [Generator and oracle](../../sss/suites/ascii_school/dnpa_binding.py) · [Tests](../../sss_integration/test_dnpa_forecast.py) · [Audit](../../tools/residual/audit_dnpa_v7.py)

[V6 query binding with matched coverage](dnpa-v6/README.md) · [Generator](../../sss/suites/ascii_school/dnpa_binding.py) · [Tests](../../sss_integration/test_dnpa_binding.py) · [Audit](../../tools/residual/audit_dnpa_v6.py)

V3–v13 measure fresh synthetic panels with their own denominators. Practice replay verifies reproducibility and adds no independent samples. See each report for retained gains and regressions. These studies leave the [historical 21-skill benchmark](dense3072/README.md) unchanged.

[V5 field readiness and demand reversal](dnpa-v5/README.md) · [Generator](../../sss/suites/ascii_school/dnpa_fields.py) · [Tests](../../sss_integration/test_dnpa_fields.py) · [Audit](../../tools/residual/audit_dnpa_v5.py)

[V4 partially available reader credit](dnpa-v4/README.md) · [Generator](../../sss/suites/ascii_school/dnpa_readers.py) · [Tests](../../sss_integration/test_dnpa_readers.py) · [Audit](../../tools/residual/audit_dnpa_v4.py)

[V3 route learning, copying and raw tokens](dnpa-v3/README.md) · [Generator](../../sss/suites/ascii_school/dnpa_routes.py) · [Tests](../../sss_integration/test_dnpa_routes.py) · [Public audit](../../tools/residual/audit_dnpa_v3.py)

[V2 fixed-route regularization and optimizer drift](dnpa-v2/README.md) · [Protocol and generators](dnpa-v2/PROTOCOL.md) · [Public replay](../../tools/residual/audit_dnpa_v2.py)

[Three-seed results and causal diagnostics](dnpa-v1/README.md) · [Aggregate curves](dnpa-v1/curves.jsonl)

[Study overview](DNPA.md) · [30.48M parent study](dense3072/README.md)

| Question | Evidence | Scope |
|---|---|---|
| Does a shared boundary receive both derivatives once? | [Manifest and sum](../../sss_integration/dnpa_credit.py) · [Identity tests](../../sss_integration/test_dnpa_credit.py) · revision `76d2ee5` | Analytic, finite difference, reverse order, cancellation, disconnected and invalid consumer sets. Fixture only. |
| Are the paired tasks answerable? | [Generator and interventions](../../sss/suites/ascii_school/dnpa_pairs.py) · [Independent parser](../../sss/suites/ascii_school/dnpa_lookup.py) · [Tests](../../sss_integration/test_dnpa_student.py) | Both original queries and all seven edits are checked by deterministic traversal. |
| Do split derivatives recover the reference update signal? | [Student](../../sss_integration/dnpa_student.py) · [Split vs joint test](../../sss_integration/test_dnpa_student.py) | All parameter gradients on a six-table CPU fixture, for fixed and straight-through selection. The straight-through check uses the same surrogate on both sides. |
| Does changing producer credit affect copying or routing? | [Training adapter](../../sss_integration/dnpa_train.py) · [Protocol below](#pilot-v1) | Exploratory synchronous comparison. The independent routing subnetwork always receives downstream gradients where differentiable. |

## Recreate the synthetic data and check the published claims

Run these commands from a checkout with Python 3.12. They use the standard
library and the checked-in reports. They require no model checkpoints.

```sh
python -BS -m tools.residual.replay_dnpa_data
python -BS -m tools.residual.audit_dnpa
python -BS -m tools.residual.audit_dense3072
python -BS -m unittest sss_tests.test_dnpa_evidence tools.residual.test_audit_dense3072
```

The [data replay](../../tools/residual/replay_dnpa_data.py) regenerates 1,536
practice tables, 192 validation tables and 192 held-out tables. The generator
checks the answers by independent traversal and rejects overlapping graph
families across the splits. Replay compares all three panel hashes and four
epochs of batch order per seed against the [18 run settings](dnpa-v1/summary.json).
The [regression tests](../../sss_tests/test_dnpa_evidence.py) also check the
reported endpoint counts, response to edits, shuffled queries and plot.
These checks cannot reproduce trained weights or recover individual outcomes
from aggregate counts. See the training and independent replay steps below.

To create a local practice file, choose a new output path. Validation and
held-out examples stay out of the export.

```sh
python -BS -m tools.residual.replay_dnpa_data --practice /tmp/dnpa-practice.jsonl
```

Each line holds one zero-based table index, 24 ordered fact triples
`[source, relation, destination]`, one start ID, two relation paths and two
integer targets in the same order as the paths. Targets are labels. Keep them
out of the input. For ASCII scoring, format each target as `N` and three
zero-padded digits followed by the end-of-turn token. The file follows
generation order. Use `practice_order(seed)` to obtain training batches.

## Pilot v1

Run with Python 3.12, PyTorch 2.14.0+cu132 and one allocated CUDA device.
Use a fresh output path per combination. The JSON lines contain split and
order hashes, checkpoint digests and aggregate validation curves. Keep local
state files private. Each snapshot is for evaluation only. Long experiments
require optimizer, RNG and cursor restoration and a split restart check.

```sh
python -B -m unittest sss_tests.test_dnpa_lookup sss_integration.test_dnpa_credit sss_integration.test_dnpa_student
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -Bu -m sss_integration.dnpa_train "$OUT" "$SEED" "$SELECTOR" "$ARM" --device cuda --steps 192
```

Use seeds 6101–6103. For `fixed` run `bp`, `dni`, `conditioned` and `zero`.
For `ste` run `bp` and `conditioned`. The zero control freezes the producer.
AdamW uses learning rate 0.001, weight decay 0.01 and separate norm caps of
one for the student and predictors. Each update uses 32 tables with two
answers apiece. Each epoch permutes 1,536 practice tables. The fit probe
uses the first 192 practice tables, including possibly unseen rows early in
training. Validation and held-out each have 192 separate tables. Evaluate
every 24 updates including step zero. The validation timer starts after data
preparation and includes scoring and checkpoint writes. It includes cold
startup costs and excludes any later independent probes.

The 24 facts form two or three relation-specific permutations over 12 or
eight entities. Both queries share a start and all but their final relation.
Within a pair, length, graph degree and endpoint frequency stay fixed.
One to three hops have equal representation. Check key, last relation and
necessary edge changes against order, ID substitution, irrelevant edge and
alternative path controls. Graph identity ignores serialization and node
renaming while preserving relation labels. Entity strings and individual facts
can recur. This panel tests new tables within the trained range. It cannot
by itself establish transfer to new lengths, isolated new facts, other
tasks or raw-prompt reasoning.

### Independent replay

The training code is [revision 7318d6c](https://github.com/CC-David-CC/sss/commit/7318d6c160fe20d45bae4eb33b404efcbc7419c4) on this branch.
Use the [read-only probe](../../sss_integration/dnpa_probe.py) on the 18
state directories. Each directory must contain its training log as
`curve.jsonl` and the snapshots as `states/step-*.pt`. Thus in the training
command above, set `OUT` to `$RUN/states` and redirect stdout to
`$RUN/curve.jsonl`. Run once per new directory. Keep the detailed probe
files private. The [reducer](../../sss/suites/ascii_school/dnpa_report.py)
requires the complete paired block. Only aggregate outputs belong in Git.

```sh
python -B -m unittest sss_integration.test_dnpa_probe sss_tests.test_dnpa_report
python -Bu -m sss_integration.dnpa_probe --device cuda "$ROOT"/*-v1
python -B -m sss.suites.ascii_school.dnpa_report "$REPORT" "$ROOT"/*-v1/probe.json
```

[Probe tests](../../sss_integration/test_dnpa_probe.py) cover direct single
and shared derivatives, unseen fan-out, undefined cosines, causal edits,
scale and noise. [Aggregation tests](../../sss_tests/test_dnpa_report.py)
cover pairing, missing outcomes, dependence and retention. The probe checks
every snapshot digest and replays validation counts. It also records the
initial student and predictor identities checked across treatments.

* **DPI-01 and DPI-05.** For each frozen student compute the derivative of
  mean next-token loss with respect to one table. Average over consumers
  when scoring a joint objective. Compare one query, both original queries,
  and three queries including a changed key. Only two are used in training.
  Check agreement with the sum of the separate derivatives scaled by the
  consumer count for one and two queries. The training mean is one vector
  over all practice steps, queries and rows, broadcast to every row. The
  ratio is summed squared error divided by summed squared exact credit.
  Zero has ratio one for nonzero targets. Cosines omit zero norms. The
  shifted control rolls the read weights by one table.
* **Stability and routing.** Score both original queries and form a group
  from the first query plus all seven edits, including the second query.
  Both-correct counts require exact generated answers. A flip alone gets no
  credit. For relevant edits, sum teacher-forced log probabilities over all
  five tokens. Subtract the edited answer score from the original answer
  score on each input. Directional success requires positive before and
  negative after. Align selected keys and retrieved IDs after renaming.
  Read distance measures raw feature change. Forced prefix reads compare
  partial retrieval against the ultimate answer on still-active queries.
* **Retention.** Require failure at zero and success at both 96 and 192.
  The early window uses 0, 48 and 96. Success between observations is
  unknown. Compare C−A, D−B and their difference for the route-gated
  ablation. Show paired seed counts and percentile intervals from 2,000
  joint resamples of 192 graph families, conditional on the three seeds.
  Five percentage points of retained groups is the exploratory practical
  threshold. Instrumented time adds the recorded training-window wall time
  and per-snapshot probe time. It omits process launch and panel construction.
  Cold compilation and diagnostic costs preclude deployment speed claims.

## Independent reference packet machine

The controller reported that the optional
[RPM examples/check_sss.py cross-check](https://github.com/CC-David-CC/reference-packet-machine/blob/23d2d501e2680d78505beea0ca3acbc742cfa3e165310e7052f42c59ae4c57a4/examples/check_sss.py)
at `23d2d501e2680d78505beea0ca3acbc742cfa3e165310e7052f42c59ae4c57a4`
agreed with [SSS at c4ae706f458d5f93468fff5bc11678058815ea59](https://github.com/CC-David-CC/sss/commit/c4ae706f458d5f93468fff5bc11678058815ea59)
on all 4,224 original v3 queries under two schedules, 2,304 additional
edits and fact provenance. This checks execution and provenance independently
of neural training. SSS requires no RPM installation.
