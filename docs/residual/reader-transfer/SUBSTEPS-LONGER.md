# A longer test of delayed transfer in the three original readers

**Proposal for a new follow-up.** The outcome of the
[original lag study](SUBSTEPS-LAG.md) belongs to its own fixed
horizon of 147,456 updates. A later success cannot change that
result. This proposal uses more of the same training to ask whether
apparently stable behavior persists, reverses, or changes sharply much
later. None of the eight proposed additional blocks per seed has
been measured.

On the original practice stream, reader 7613 had 174 fresh familiar
answers at both 98,304 and 110,592 updates. Correct answers with
both locations ranked first increased from 21 to 34, offset by
13 fewer answers with at least one location missed. At 122,880
the corresponding counts were 183 and 40. The [earlier readings](paired/substeps/learning-98304/readings.csv)
and the location forecast for 122,880
explain this choice of example. Offsetting movements can hide
a change in which answers succeed. These development observations
and CC-David-CC's prediction of a later jump motivated the follow-up.

Only 7613 entered the low category at first practice fit. It scored
151 of 1,728 fresh at 86,016. Both other readers were already high
at their respective first fits. Reader 7612 then lost practice fit
at 61,440. Thus there is at most **one** eligible delayed trajectory
here. The other two show how much variation can occur after success.
The new measurements cannot by themselves establish a rate across
initializations.

## Preserve the original experiments

Finish, verify and report the earlier fixed horizons separately.
Keep all three original histories in the follow-up regardless of
their final scores. Protect the [rotation follow-up](SUBSTEPS-ORDER-RETENTION.md).
Do not replace a planned history with a better performing one. Leave
any blocked run and its descendants explicitly pending.

Use only the three 30,451,712-parameter staged packet readers,
original seeds 7612, 7613 and 7614, matching minibatch streams and
zero phase shift. Bind their exact 147,456 checkpoints and their
ancestry through 98,304, including the expected model states, before
launch. Preserve their AdamW moments, global update, random states,
precision, objective, recomputation, hints, tables, view order and
batch partners. The first new update continues an incomplete epoch.
There is no reset or new teaching.

|Total updates|Composition updates|Additional full blocks|Additional practice requests per reader|
|---:|---:|---:|---:|
|147,456|122,880|0|0|
|159,744|135,168|1|98,304|
|172,032|147,456|2|196,608|
|184,320|159,744|3|294,912|
|196,608|172,032|4|393,216|
|208,896|184,320|5|491,520|
|221,184|196,608|6|589,824|
|233,472|208,896|7|688,128|
|245,760|221,184|8|786,432|

Composition starts at 24,576 updates. At 245,760 the reader has
seen exactly 768 complete passes over the 2,304 practice requests
in batches of eight. This is a measurable endpoint, with no claim
that every skill should have emerged by then. Every training
request uses AA, AB or BB. BA stays absent. Do not add examples,
alter the split or open a reserved bank.

After all 24 rotation blocks, run the three seeds in increasing order
at each endpoint before
advancing to the next. Report the full grid at 196,608 and again
at 245,760. Keep all clocks and guard failures, including retries.
Keep the original storage floors, 30-minute limit, 400 MB per archive,
archive readback, optimizer split check, reproducible boundary
replay and one-device
admission rules. Each block adds 9,830,400 training positions.
Across all three histories that is 235,929,600 new positions.
No partial cohort supports the final conclusion.

## Which change would count?

Keep the original first-fit definition, at least 2,189 correct
stopped answers out of 2,304 familiar practice requests. Keep the
original fresh threshold of at least 1,556 out of 1,728. The
original low category at first fit is fewer than 432 fresh answers.
Never move the first-fit date forward after an interruption.

For each seed, record every pair of **consecutive** full readings
after its first fit where both readings pass practice and fresh
thresholds. Separate the first observed high reading, the second
confirming reading and subsequent losses of either threshold. For
any first pair that straddles 147,456, label both dates explicitly.
The primary question concerns a history with low fresh performance
at first fit, no earlier high reading and no loss of practice fit
between then and the later horizon.

At each new milestone, count sustained late transfer only if those
conditions hold and both of the final two consecutive readings clear
both thresholds strictly after first fit. Also check this rule at every
consecutive pair ending from 147,456 onward. Report separately whether
it was already present at
147,456, appeared later, was lost and recovered, appeared but faltered,
or remains unobserved. A history that loses practice fit can make a
valuable recovery. Preserve its outcomes separately. A later jump
does not by itself identify the learning mechanism.

## Keep the harder checks separate

Show the full series from 36,864. For each seed on familiar and BA
requests separately, compare original answers, strict groups, correct
first locations, correct second locations and correct answers with
both locations. Keep the same held-out tables, also reporting
validation and practice. Count continuing, lost and gained strict
successes at consecutive boundaries. A retained strict success is the
*same* group right on all six
views at both readings. Require at least 519 of 576 on each of
validation and fresh for BA, and independently at least 1,556 of
1,728 on each for familiar groups. Keep [edits that change the
program](paired/BA-VIEWS.md). Report the first simultaneous pass on
both panels for each family, subsequent breaks and the final status.
Keep BA and familiar accuracy separate. The joint count requires
both locations ranked first and an exact original answer with a stop.
It need not satisfy the other five views or prove causal use.

Use the [previously specified loss comparison](paired/substeps/LAG-LOSS-PLAN.md)
on eight **additional** adjacent intervals for each reader, starting
with the forecast at 147,456. Preserve the two loss definitions and
the direction of each change at recorded precision. Show ties and
the available room to improve. Keep these follow-up results separate
from the original twelve forecasts.

A change is localized between full readings, 12,288 updates apart.
The intermediate 3,072-update probes check fields only. Report the
largest observed original fresh gain and decline in each history and
family, both over the full series and within the extra eight blocks.
Give the endpoints for all ties, leaving an absent direction blank.
Report the observation times and counts descriptively. The readers are few,
and the
measurements share training history and development tables. These
comparisons do not establish a universal time to learn or a permanent
failure to generalize.
