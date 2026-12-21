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
