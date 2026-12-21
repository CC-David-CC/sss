# Does length-balanced practice change the decision to make another call?

Exploratory screen on sealed round-512 dense parents, seeds 4201–4203. Each SSS update replaces four of the 24 lookup exercises with two single calls and two pairs. Retain full-weight AdamW at 0.0001375 for two trials of 24 updates. Within seed the three curricula share label order, targets, total tokens and the same 20 remaining lookup exercises per step. Pad between sentences with spaces. X gives pairs 52 characters and singles 40, Z reverses this and Y balances both lengths within each step. The exact distribution of spaces still varies with the request. This is a prompt-layout intervention.

Primary diagnostic is the number of matched and/not pairs with both decisions correct, across two noun forms and 32 frozen label pairs per form. Given the first correct call, the next token must be CALL for and and END_TURN for not. No tools run. A positive screen requires Y to beat X and Z within each seed at update 48. Report frozen and fresh tool exact answers and other-skill regressions separately. These variants reuse frozen labels. They are correlated development probes, excluded from training. No promotion, blind access or edits to the long runs.

Use sss_integration.ascii_head_screen with the existing bank, sealed parents, a separate output directory and the source commit. Run X to trial one for seed 4201, then XYZ through trial two for 4201, YZX for 4202 and ZXY for 4203. Check restart and the completion manifests. Budget 432 updates, 10,368 presentations and 18 trial states (about 6.6 GB of tensor payload). Timing on the graphics-sharing RTX 3070 is exploratory.

## Positional diagnostic at round 2112

[Raw choices and logit differences](call-cues.csv) · [Parent hashes](dense2112/sources.json)

All three seeds made identical discrete choices over the 32 label pairs. Removing the final sentence suppressed every second call. Replacing it with 31 spaces restored every second call. The model can make the original decision without the words of that sentence. Alternatives include position, whitespace patterns and other template cues. No general rule about length alone follows.

| Instruction after the first requested labels | Prefix tokens through first call | Continued /96 |
|---|---:|---:|
| Original | 324 | 96 |
| Remove final sentence | 293 | 0 |
| Replace final sentence with spaces | 324 | 96 |
| Replace both with some | 324 | 96 |
| Singular box with original final sentence | 322 | 96 |
| Singular box without final sentence | 291 | 0 |
| Give the requested values, plural with and | 320 | 0 |
| Give the requested values, plural with not | 320 | 0 |

Run `python -B -m tools.residual.call_cues BANK ARCHIVES` on CPU with the sealed round-2112 inputs. The 96 observations reuse 32 examples across seeds. This diagnostic concerns one teacher-forced next token. The independent training screen starts from earlier parents and tests whether layout balance improves the matched decisions.

## Training outcome

**Length balancing failed the matched-decision screen.** All three balanced runs scored zero on the primary measure. Reversing the association yielded 18 correct pairs, 17 of them from one seed. That intervention also erased the original parallel-call skill for seed 4203 (32/32 to 0/32).

| Layout | Both decisions correct per seed /64 | Fresh /504 | Frozen /2025 | Paired calls /96 | Box task /96 | Parent hits lost | Training seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| Initial | 0, 0, 0 | 364 | 1443 | 94 | 92 | 0 | — |
| X correlated | 3, 0, 0 | 339 | 1397 | 95 | 65 | 90 | 26.35 |
| Y balanced | 0, 0, 0 | 344 | 1394 | 93 | 64 | 92 | 26.17 |
| Z reversed | 1, 17, 0 | 332 | 1350 | 52 | 57 | 136 | 25.54 |

Fresh panels change across trials and match across arms within trial. Frozen scores use the same items. Box includes requests that need no call. Seconds sum training only across seeds and exclude evaluation, saving and restart. Comparisons with the long runner require a common timing boundary. No arm demonstrated reliable transfer. All three conditions supplied positive single and parallel requests, but no explicit negative instruction naming a second box. An informative next test would pair inclusion and exclusion commands in practice with disjoint wording on the probe. Keep ordinary skill replay matched and measure unwanted extra calls separately.

[Audited results](call-screen.csv) include the initial state and both trials. Training source `80ba84116cdc72a1784b2f01a068749052d85fec`. All 18 trial states verified. Seed 4201 X resumed after trial one. Recreate the report with `python -B -m tools.residual.call_report BANK RUN_ROOT`. The reporter checks item identities, transitions, checkpoints, moment steps, matched budgets and source pins. It reads recorded probe decisions. No blind items were used.

## Explicit inclusion and exclusion

Arm V repeats Y with both labels visible for singles and pairs. Within a seed and step keep all supervised target bytes, masks, result order and prompt lengths identical to Y. Use the singular box template for both decisions, connecting labels with and or not. The diagnostic changes the answer instruction and also tests plural wording. This tests limited template transfer, with the connective shared between practice and probe. It cannot establish general understanding of negation.

Compare against the verified Y trials after 48 updates. Primary screen requires more matched pairs for every seed. Report ordinary box, paired and overall scores plus parent hits lost separately. Older Y runs took place earlier, so avoid a throughput ranking. Use the same isolated protocol with V and a separate output root, 144 updates and approximately 2.2 GB checkpoint payload.

### Outcome after explicit practice

[Audited observations](call-explicit.csv) · Source `c5754a777ce716645dbd98692303d5a5f88f7b3d`

Explicit practice passed the narrow decision screen in all three seeds at update 48. At update 24 V still scored zero across all seeds. A correct pair requires both next tokens to be right, given the first call. Complete transcript success remains a separate requirement.

| Seed | Matched Y → V /64 | Single noun V /32 | Plural V /32 | Fresh Y → V /168 | Frozen Y → V /675 | Complete parallel transcripts Y → V /32 |
|---|---:|---:|---:|---:|---:|---:|
| 4201 | 0 → 40 | 19 | 21 | 123 → 123 | 504 → 504 | 30 → 32 |
| 4202 | 0 → 16 | 15 | 1 | 122 → 122 | 500 → 500 | 31 → 31 |
| 4203 | 0 → 3 | 0 | 3 | 99 → 92 | 390 → 371 | 32 → 11 |
| Total | 0 → 59 | 34 | 25 | 344 → 337 | 1394 → 1375 | 93 → 74 |

For exclusion prompts V predicted zero unwanted calls in 96 singular examples but 61 in 96 plural examples. On positive prompts V continued 34/96 singular and 86/96 plural. Always stopping gets all exclusions right. The joint score prevents that shortcut. Both noun forms reuse the same label pairs. Next test should balance noun form independently of the connective and preserve ordinary replay. This is insufficient evidence to promote V.

The resource guard stopped seed 4203 after its first trial while inactive staging copies were being compressed on the same host. After pressure subsided, replay verified the saved state and completed the second trial. No trial was counted twice. Rebuild the CSV with `python -B -m tools.residual.call_report BANK ORIGINAL_ROOT EXPLICIT_ROOT c5754a777ce716645dbd98692303d5a5f88f7b3d`. The original control report predates the extra noun columns.

## Noun balance protocol

W compares with V on the same three round-512 parents. Each group of four updates crosses singular and plural wording with inclusion and exclusion, 40 and 52 characters, and both result orders for parallel calls. Keep first and second labels, answers, target positions, optimizer, training seed and ordinary replay unchanged. Adding es reduces the padding before the answer instruction by two spaces. This tests noun and spacing together. The templates are synthetic and sometimes unidiomatic.

At update 48 require more joint successes than V in every seed for a positive screen. Report false second calls on plural exclusions, missed calls on inclusions, fresh answers, frozen answers and losses. A drop in false calls alone can arise from always stopping. Use the same three-seed procedure with W, 144 updates and six new checkpoints. No promotion.

### Noun balance outcome

[All audited observations](call-noun.csv) · Training source `7eaa9a859e1e17ca36ff71f4769583faac04b020`

The intervention failed the primary screen on all three seeds. It reduced false continuations on plural exclusions from 61 to 2 of 96, but correct continuations on plural inclusions fell from 86 to 12 of 96. On singular inclusions it fell from 34 to zero of 96. In aggregate the models made 14 second calls across 384 decisions, down from 181. Always stopping would also eliminate unwanted calls.

| Seed | Joint decisions V → W /64 | Plural unwanted V → W /32 | Fresh V → W /168 | Frozen V → W /675 | Parallel transcripts V → W /32 |
|---|---:|---:|---:|---:|---:|
| 4201 | 40 → 2 | 9 → 0 | 123 → 123 | 504 → 502 | 32 → 32 |
| 4202 | 16 → 8 | 31 → 0 | 122 → 120 | 500 → 499 | 31 → 31 |
| 4203 | 3 → 0 | 21 → 2 | 92 → 98 | 371 → 389 | 11 → 29 |
| Total | 59 → 10 | 61 → 2 | 337 → 341 | 1375 → 1390 | 74 → 92 |

The apparent ordinary transcript improvement came entirely from seed 4203. Neither approach merits promotion. These probes measure one decision conditional on a correct first call. They reuse examples across noun forms and cannot estimate independent user-request error rates. For the next intervention, prioritize the difference between the logits for a matched inclusion and exclusion and require ordinary transcript retention. More changes to spacing alone have low priority.

Reproduce via `python -B -m tools.residual.call_report BANK V_ROOT W_ROOT 7eaa9a859e1e17ca36ff71f4769583faac04b020 --noun`. Disk reserve delayed the third launch. The I/O guard stopped seed 4203 after saving update 24. Its verified restart finished update 48 without repeating the first trial. All six new and six comparison checkpoints were checked. Timing is unsuitable for comparing performance across these attempts.
