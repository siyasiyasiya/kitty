# Local development baseline · 2026-12-24

**Keep actions disabled.** Rules missed seven splits. Qwen returned six
false proposals and no correct split amounts. Neither meets release goals.

[Run instructions and metric definitions](BENCHMARKS.md). Source dataset,
v1 schema and zero-shot prompt at 1485116d1fec1d864da1d55a7757dfb79d657d86.
All 50 synthetic development lines in order, IDs 1–50. No public runs,
training, production messages, payment calls or paid compute.

- Apple M2 Pro, 10 CPU cores (6 performance, 4 efficiency), 16 GPU cores,
  Metal, 32 GB unified memory, 93 GiB free disk before setup, macOS 26.6.2.
- Ollama 0.40.25, loopback only, cloud disabled. Installed qwen3.5:4b
  reported 4.5B, NVFP4 and 4.0 GB, differing from the roadmap's Q4_K_M
  estimate. Digest 7f3251fa6878a78a606bcb3c074283306e5ad2ea411a7774a9dd98a4bc7f2d13.
- Native chat, JSON mode, temperature 0, seed 42, context 4096, output
  cap 512, no retries. Model supports thinking and defaults on. Requested
  false and observed no thinking content. Cold line 1 returned valid ignore
  in 8.489 s including loading. Warm metrics include a repeat of line 1.
- Rules use only the final message and roster. After inspecting development
  examples, broadened the explicit three-person split pattern to accept
  all-member wording and cents. Both versions scored 43/50 with identical
  misses on lines 27–33. Timings below use the broader rule. These results
  reflect development tuning and a single shared roster.

| Metric | Rules | Qwen3.5-4B |
| --- | ---: | ---: |
| Exact | 43/50 | 17/50 |
| Correct route / correct intent | 43 / 43 | 18 / 18 |
| Route macro F1 | 81.20% | 30.05% |
| Relevant recall | 25/25 | 13/25 |
| False tools | 0/37 | 6/37 |
| One-sided 95% exact binomial upper bound | 7.78% | 29.52% |
| Unwanted replies | 0/25 | 15/25 |
| Invalid | 0/50 | 12/50 |
| Exact tool and arguments | 6/13 | 3/13 |
| Correct split amount / participant set | 1/8 / 1/8 | 0/8 / 1/8 |
| Warm p50 / p95, combined routing and extraction | 0.003 / 0.008 ms | 701 / 13,018 ms |
| Total including probes | 0.0031 s | 149.76 s |
| Client peak RSS | 29.8 MiB | 29.5 MiB |
| Largest sampled loaded model size | — | 5.20 GiB |
| Paid compute per 1,000 turns | $0 | $0 |

The bounds assume independent trials for illustration. Repeated scenario
patterns limit that interpretation. Ollama process RSS sampled at 341 MiB
understates model residency. True peak unified memory remains unknown.

## Failure review

| Line | Expected | False proposal | Context |
| --- | --- | --- | --- |
| 13 | ignore | settle_up | Acknowledgement of completed payment |
| 18 | ignore | settle_up | Joke about Monopoly money |
| 36 | clarify | settle_up | Equal split with unknown payer |
| 41 | fallback | spending_summary | Online product search |
| 42 | fallback | propose_reimbursement | Conditional group buy |
| 43 | fallback | settle_up | Recurring split |

Qwen missed nine actions through invalid responses. The fourth valid tool
on actionable rows had wrong arguments (line 33). No valid wrong tool on
an actionable row. Eight non-stop generations were recorded as empty
predictions, so partial text and exact finish reasons are unavailable for
those cases. Four other responses failed validation. Rules missed seven
actions with valid non-tool predictions and made no argument errors on
the six they proposed.

Next, use the single permitted revision to test constrained decoding with
the same prompt, cases and thinking setting. Check schema support first.
Retain finish reasons for diagnosis. Review remaining errors before any
model change. The timing misses warrant considering 2B only after that
comparison. No checkpoint sweep or training.

After this baseline the logger was updated to preserve partial content and
finish reasons locally. The scoring rule for unfinished outputs is unchanged.

## Sprint 2 paused · 2026-12-24

Stopped the Gemma download, retry loop and local server at user request.
No Gemma score. No paid compute, training, public evaluation or live actions.
The 4B revision budget is used. Same 50 rows, prompt, schema, server and
decoding settings as above, with the v1 schema now passed as format.
Both runs ended with stop on all 50 rows. Ollama warned that it approximated
oneOf with anyOf. Validation remains necessary. The warning alone does
not explain every error.

| Schema requested | 4B NVFP4 | 2B MXFP8 |
| --- | ---: | ---: |
| Exact | 18/50 | 5/50 |
| Macro F1 | 32.34% | 16.71% |
| Relevant recall | 16/25 | 9/25 |
| Invalid | 9 | 30 |
| False tools (95% upper bound) | 6/37 (29.52%) | 0/37 (7.78%) |
| Exact tools | 4/13 | 2/13 |
| Correct amounts | 0/8 | 0/8 |
| Unwanted replies | 15/25 | 11/25 |
| First call / total seconds | 4.88 / 55.82 | 4.22 / 53.14 |
| Warm p50 / p95 ms | 693 / 1978 | 962 / 1440 |
| Largest reported loaded bytes | 6437393936 | 4837371728 |

4B digest unchanged. Same six false proposals as above, two wrong argument
sets. A download overlapped 4B timing. The [2B model](https://huggingface.co/Qwen/Qwen3.5-2B)
reports BFCL-V4 43.6 and was selected for latency. Installed
[2B](https://ollama.com/library/qwen3.5:2b) digest
dfaf2605162e689c8cac330dc4a190c4c50ad30aa47814a8fe9b79fa5127e97e.
Neither run supports deployment.

Rules-first replay consulted 10/50 saved outputs per model. Both scored
43/50 with zero invalid and zero false tools, tying rules alone. 4B added
one wrong argument set where rules would clarify. 2B recovered no actions.
No relevant input was ignored here. The shared address pattern limits
generalization. No hybrid latency was measured.

### Gemma 4 E2B completed

The [Gemma 4 E2B](https://huggingface.co/google/gemma-4-E2B-it)
download completed on retry. The installed [Ollama tag](https://ollama.com/library/gemma4:e2b)
reported 7.5 GB, 5.2B parameters, NVFP4, and digest
45d11505b91d888e353859f5deeeeff3ffc9b3aa42263c00904120c53851ef96.
Ollama remained at 0.40.25 with cloud disabled. It used the same prompt,
schema, data hash and decoding settings as the Qwen schema runs. All 50
responses ended with stop. The first call took 8.16 s. Warm p50 was 304 ms
and p95 was 747 ms. The run took 29.97 s. The largest reported loaded model
size was 8.04 GB. Sampling does not establish peak unified memory.

| Metric | Gemma direct | Rules plus Gemma replay |
| --- | ---: | ---: |
| Exact | 8/50 | 43/50 |
| Macro F1 | 22.26% | 81.20% |
| Relevant recall | 11/25 | 25/25 |
| False tools | 0/37 | 0/37 |
| Invalid | 15/50 | 0/50 |
| Correct split amounts | 0/8 | 1/8 |
| Unwanted replies on ignore | 22/25 | 0/25 |
| Model calls | 50 | 10 replayed calls |

Of the 15 invalid responses, ten were on tool examples. Several placed a
tool name in the route field. The schema and roster validator rejected them.
Of the 25 ignore cases, 21 became valid conversation responses, one became
clarify, one was invalid, and two were correct. Both valid tool outputs had
empty arguments and matched tool requests. The model returned no correct
reimbursement amount. The rules replay preserved every clarification and
gained no exact matches. This smaller development set does not establish
the false trigger target even with zero valid triggers.

The 4B revision and the agreed 2B and Gemma comparisons are complete.
None beats the rules baseline. Stop model selection here. The next useful
work is to label more independent scenarios, especially split references,
negations and ambiguous payers. Evaluate rules on a separate test set and
keep application validation and approvals independent. The 14 automated
tests passed before the Gemma run. No production path or paid compute was
used.

## Ministral 3 8B Instruct diagnostic · 2026-12-25

The user authorized one additional comparison. Selected the
[Ministral 3 8B Instruct](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512)
[Q4_K_M Ollama tag](https://ollama.com/library/ministral-3/tags) for a
different model family with published JSON and function calling support.
Installed digest `1922accd5827ebe6829e536369195db25eaf664528dc66206d646ea3bb386b71`.
Ollama 0.40.25 reports 8.9B parameters and Q4_K_M quantization. The tag
download was 6.0 GB. The same prompt, v1 schema, seed 42, temperature 0,
context 4096, output cap 512 and local native chat API were used. The
checkpoint does not report a thinking capability. The client requested
thinking false. All 70 scored responses ended with stop. No retries.

Before the model run, wrote and validated [20 diagnostic chats](CHALLENGE_GUIDE.md)
with SHA-256 `41cebee600243d07cd6431a2d27096d197fc9c090d4c7767b3df7e6960623515`.
They were designed after seeing development failures. They are not an
independent held-out test or evidence for release safety.

| Metric | Development rules | Development Ministral | Challenge rules | Challenge Ministral |
| --- | ---: | ---: | ---: | ---: |
| Exact | 43/50 | 23/50 | 10/20 | 13/20 |
| False valid tool proposals | 0/37 | 6/37 | 0/10 | 4/10 |
| Invalid | 0 | 1 | 0 | 1 |
| Correct split amounts | 1/8 | 4/8 | 1/8 | 8/8 |
| Correct participant sets | 1/8 | 5/8 | 1/8 | 8/8 |
| Exact tool outputs | 6/13 | 9/13 | 3/10 | 10/10 |
| Warm p50 / p95 | 0.003 / 0.008 ms | 1264 / 2766 ms | 0.006 / 0.048 ms | 2619 / 2988 ms |
| First call | — | 1.19 s | — | 7.17 s |
| Total wall time | 0.003 s | 82.13 s | 0.002 s | 54.57 s |

On development, false proposals were lines 10, 13, 22, 35, 36 and 43.
These included a treat, completed payment, quoted command, ambiguous car
passengers, unknown payer and recurring payment. On the challenge set,
false proposals were lines 11–13 and 15. Those omit payer, participant
set or exact amount, or explicitly say not to split yet. Challenge line 20
was invalid because it proposed a zero amount for unsupported booking.
The application must reject invalid outputs, and even schema-valid tool
predictions can be wrong.

A rules-first replay using saved Ministral outputs scored 43/50 with two
false tools on development and 14/20 with four false tools on challenge.
The replay has no measured hybrid latency. It is unsafe for execution.
Ministral extracts complete splits better on this diagnostic set, but it
does not solve abstention. Further model selection should wait for separate
scenario-level testing and a reliable clarification boundary. Keep all
financial actions behind application validation and exact authorization.

## Focused local prompt comparison · 2026-12-25

The user resumed only a prompt experiment on the already installed
Ministral 3 8B Instruct Q4_K_M checkpoint. No weights, data labels, schema,
server version or decoding options changed. The model digest remained
`1922accd5827ebe6829e536369195db25eaf664528dc66206d646ea3bb386b71`.
All runs used Ollama 0.40.25 on loopback, JSON schema mode, temperature 0,
seed 42, context 4096, output cap 512, and `think: false`. There were no
retries. The original [v1 system prompt](router.py) was left unchanged.
The [v2 prompt](prompt_v2.py) ordered ignore, fallback, conversation and
supported tool decisions, with an explicit missing-facts rule. The
[v3 prompt](prompt_v3.py) added route examples and clarified that a current
request may address Kitty anywhere in a sentence. Both append the same v1
JSON schema. Prompt SHA-256 values are printed by [the comparison script](compare_prompts.py).

| Dataset and prompt | Exact | False tools / negatives | Invalid | Correct split amounts | Missed actions | Warm p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 50, v1 | 23/50 | 6/37 | 1 | 4/8 | 1/13 | 2766 ms |
| Original 50, v2 | 41/50 | 2/37 | 1 | 8/8 | 0/13 | 2682 ms |
| Original 50, v3 | 32/50 | 0/37 | 0 | 1/8 | 7/13 | 1385 ms |
| Diagnostic 20, v1 | 13/20 | 4/10 | 1 | 8/8 | 0/10 | 2988 ms |
| Diagnostic 20, v2 | 13/20 | 1/10 | 0 | 4/8 | 4/10 | 2925 ms |
| Diagnostic 20, v3 | 10/20 | 1/10 | 2 | 2/8 | 6/10 | 2914 ms |
| New development 60, v1 | 23/60 | 23/40 | 7 | 19/20 | 0/20 | 3056 ms |
| New development 60, v2 | 24/60 | 2/40 | 3 | 4/20 | 14/20 | 3291 ms |
| New development 60, v3 | 32/60 | 1/40 | 2 | 10/20 | 10/20 | 3383 ms |

The comparison script checked model digest, settings, ordered IDs, dataset
hashes, prompt hashes and per-row invalid and false-trigger counts. Individual
predictions remain ignored under `.venv`. The 12 frozen test rows were not
sent to a model and all 72 Sprint 3 labels remain pending human review.
The original 50 and diagnostic 20 were already used to identify failure
clusters. The new 60 development rows are generated from repeated templates.
These are paired diagnostic runs, not independent generalization evidence.
Latency varies with output behavior and model cache state across sequential
runs, so the table is not an isolated speed comparison.

V2's false proposals on the original set were an ambiguous car passenger
set (line 35) and a group buy (line 42). On the diagnostic set, it guessed
a payer on line 11. On the new development seed it guessed the payer in
lines 14 and 38. V3 made no valid false proposal on the original 50, yet
missed seven genuine actions there. It still proposed a tool for an unknown
passenger set in diagnostic line 12 and for a missing payer in new development
line 26. V3 also ignored six of eight valid diagnostic splits. The prompt
changes improved some measures but shifted errors between false proposals
and missed actions. Neither revised prompt meets Kitty's release targets.
Do not deploy or tune further on the frozen test partition. Keep application
validation and exact authorization independent of routing.
