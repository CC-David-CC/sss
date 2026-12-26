# ASCII School

[Frozen Level 0, separate research branches and replay checks](ASCII-LEVELS.md)

[First matched training results and the six shape checks](ASCII-SCHOOL-RESULTS.md)

[The 21 skill definitions](../sss/suites/ascii_school/__init__.py) cover short English, numbers, punctuation, simple code, exact retrieval and typed chat. They appear under **ASCII School** in the SSS tree. The suite uses the existing [SkillTree and SkillGuardRunner](../sss/guard.py). It has its own versioned exercise generator, separate from the foundations graph.

## Try it without a GPU

Run these commands in a checkout with Python 3.11 or later. Use a fresh private directory for each bank. The generator makes all examples locally.

```sh
umask 077
python3 -m sss tree
python3 -m sss suite ascii-school
python3 -m sss ascii-school prepare private/bank
python3 -m unittest sss_tests.test_ascii_school
```

The [generator](../sss/suites/ascii_school/exercises.py) lives in the source tree. The generated bank lives outside the package. Keep its seed, answers, validation and blind examples private. Reuse one frozen bank to compare models. Running prepare again in another directory draws a different seed. To inspect a model's active tree, use `python3 -m sss ascii-school tree private/bank MODEL_CONTRACT_ID` with that host's 64-character contract digest.

| What the model practices | Skill names under `ascii.` |
| --- | --- |
| Read simple passages, sort, count and do arithmetic | primer, read, alphabet, count, math, story |
| Compare text, repeat a pattern, handle symbols | copy, equal, repeat, wildcard, prefix_suffix, brackets |
| Track assignments, list positions and changes | variable, list_item, revision |
| Follow a path and find an exact value | path_check, lookup, needle |
| Choose a tool, match replies by ID, ask which place | tool_box, tool_pair, weather |

The default bank has 24,195 practice examples, 675 validation questions and 675 blind questions. Most skills contribute 32 questions per evaluation split. Each group of eight path questions varies the starting point and changes a link between two maps. Each group of seven retrieval questions swaps two values near the beginning, middle and end and includes a missing key. Both groups stay together when the bank is split. The 35 retrieval questions in each evaluation split include five missing keys. A model can score five by always saying MISSING.

[Independent rules](../sss/suites/ascii_school/oracle.py) recompute the answer. The [chat projection](../sss/suites/ascii_school/chat.py) checks typed messages, function calls, results and IDs. Inputs use printable ASCII, tab and newline. Special control tokens are outside that alphabet. The tiny 128-entry vocabulary is an experimental representation of a subset of Responses. Tool results are scripted. There is no shell, API call, permission grant or live Weather lookup.

## How a round works

1. SSS binds the model contract to a frozen skill tree. Each practice lesson has a content identity. Each evaluation question has a prompt identity and a separate checker identity covering the fixture. The guard searches the actual practice tokens for protected prompts before training.
2. The host scores the starting weights. SSS selects lessons from weak or regressed skills and interleaves review from the others. Every round covers every skill. The host checks the lesson order and applies full-weight updates only to the selected examples.
3. SSS checks every validation question after each round. A pass requires the exact assistant output at **every** supervised position, including call arguments, multiple turns and stops. The reference host uses causal next-token argmax with the correct prefix. Partial token accuracy is a separate diagnostic. It does not count as solving the task.
4. An earlier protected pass that is lost blocks qualification even if the total improves. The protected set grows after rounds without a protected loss. The audit also reports gains and losses since the immediately preceding round.
5. Every skill must reach 90 percent with no protected regressions before SSS scores the original and candidate on the blind set. Exhausting the budget leaves the candidate unqualified. SSS never deploys these models.

## Run the optional CUDA study

Work from the repository root with a CUDA build of PyTorch supporting BF16, grouped query attention and fused AdamW, plus NumPy. The core SSS commands above use only Python's standard library. Supply your own GPU allocation and private storage. This research adapter uses PyTorch for the model and optimizer. PCC continues to own production inference and deployment.

```sh
python3 -m sss_integration.ascii_school_cuda private/bank private/dense --profile small --budget 2048
python3 -m sss ascii-school audit private/dense
```

For the larger model, reserve enough capacity for full weights and both optimizer moments. Weights are split between the run and scratch directories. Save moments on durable storage if you need them after a reboot. The three parts total about 32.4 GiB for the baseline, plus filesystem margins. Choose fresh destinations for each candidate.

```sh
python3 -m sss_integration.ascii_school_cuda private/bank private/moe \
  --profile baseline --budget 2048 \
  --scratch private/weights-b --moments private/moments
python3 -m sss ascii-school audit private/moe
```

The default study starts from fresh weights and allows ten rounds of 2,048 lessons. Each optimizer step covers 32 lessons. The token budget limits the padded microbatch inside an update. It does not change the number of assigned lessons. Ten rounds amount to 20,480 lesson presentations, less than a full pass over this bank. A study stops early on qualification. The small profile reloads its first checkpoint into a fresh network and optimizer and repeats all validation checks before continuing.

Each run contains the policy, selection receipts, candidate hashes, question outcomes and a final `skill-report.json`. [The audit](../sss/suites/ascii_school/audit.py) recomputes scores and checks the selection and checkpoint identities against the receipts. Compare the per-round practice digests before calling two runs matched. Once skill scores diverge, adaptive practice can also diverge. Use additional independent seeds before drawing conclusions about a model shape.

## Longer checks

```sh
python3 -m sss ascii-school paths private/paths.jsonl
python3 -m sss ascii-school needle private/long.jsonl --context 1048576
```

The first command creates 240 questions with four through eight links. The active bank uses one through three. The second creates seven retrieval checks, reserving 32 positions for the answer in the ASCII encoding. Supported totals are 512, 2,048, 8,192, 32,768, 131,072, 524,288 and 1,048,576. These exports verify the fixtures only. They stay outside the active tree, whose 65,536-byte per-question limit still applies. They do not establish a model's usable context window.

## Compare six sparse shapes

Use the same private bank for every run. Each profile gets one round of 512 lessons, 16 optimizer updates and all 675 validation questions before and after training. The optional `--screen` mode records measurement receipts and candidate identities and releases the weights after the check. It requires a single round and separate run directories. Normal training still saves checkpoints.

```sh
for profile in thin14 wide wide14 baseline baseline14 large
do
  python3 -m sss_integration.ascii_school_cuda private/bank "private/screen/$profile" \
    --profile "$profile" --screen --rounds 1 --examples 512 --batch 32 --budget 1024
  python3 -m sss ascii-school audit "private/screen/$profile"
done
```

Compare `practice_digest`, training tokens and supervised labels first. The selection can differ when SSS sees different weak skills. Training tokens per second include the forward pass, backward pass and optimizer. Wall time for initialization, validation and hashing is separate. This short test is useful for checking memory and update speed. Learning quality needs longer runs and multiple seeds.

## Verify a saved MoE checkpoint

Keep the trusted manifest and both weight shards with the optimizer state. Use the optional host environment. Verification runs on the CPU. If the files are all in one directory, omit the two directory arguments.

```sh
python3 -m sss_integration.ascii_school_checkpoint private/moe/round10.json \
  --scratch private/weights-b --moments private/moments
```

This checks the file hashes, candidate metadata, reconstructed weight identity and coverage of optimizer moments. Only use trusted files with a separately verified manifest. Verification does not grant automatic permission to continue from an unqualified parent.
