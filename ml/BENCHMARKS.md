# Sprint 1 local benchmarks

Run the [offline setup](README.md#reproduce-the-checks) from a clean
feature checkout. On this Mac Homebrew installed Ollama with MLX and
Python 3.15 dependencies and upgraded ca-certificates, mpdecimal,
openssl@4, sqlite, xz, lz4 and zstd. The harness uses a separate Python
3.14.6 venv with jsonschema 4.26.0. No login service is required.

In a dedicated terminal, install Ollama once if missing and start the server.

```sh
brew install ollama
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 ollama serve
```

From ml with the venv active, run the following. The pull requires network
access. Use only the synthetic development file. Stop the foreground server
with Ctrl-C when finished.

```sh
export OLLAMA_HOST=127.0.0.1:11434
ollama pull qwen3.5:4b
ollama show qwen3.5:4b
ollama list
python benchmark.py rules
python benchmark.py qwen3.5:4b
```

[benchmark.py](benchmark.py) pins the model tag and decoding options.
It uses [native thinking control](https://docs.ollama.com/capabilities/thinking)
instead of relying on the [compatibility endpoint](https://docs.ollama.com/api/openai-compatibility).
No proxy, redirects, retries, actions or remote inference. The first selected
case doubles as a schema-checked warmup and is repeated in the scored run.
An unexpected thinking field with content or an opening think tag aborts.
An unfinished generation counts as invalid. HTTP failures abort the run.
The zero-shot v1 system prompt includes the schema. JSON object mode still
requires validation against v1 and the trusted roster.

Both commands default to file order. Pass the same `--limit N` to both for
a seeded sample without replacement (1–50). Each run replaces the matching
model's .venv/*.jsonl predictions (warmup first) and, on success, .venv/*.json
summary. Check input hash and ordered one-based IDs before comparing.
Keep raw logs, weights and per-case outputs local.

Warm latency uses nearest-rank percentiles of sequential client calls,
including prompt construction, transport and generation. Scoring and
memory probes are outside each call. Total wall time includes warmup,
probes, logging and scoring. Start with an unloaded model for cold timing.
Mac client high-water RSS comes from getrusage. After each model response,
sample the sum of RSS for processes named ollama and the loaded size
reported by /api/ps. RSS can double-count shared pages and miss short
peaks or GPU allocations. Model size is a separate runtime estimate.
Neither establishes peak unified memory. Paid inference fees exclude
electricity and hardware.

Relevant recall counts valid non-ignore outputs on non-ignore inputs,
even if the route is wrong. Macro F1 averages route F1 across labels
present in gold or valid predictions. Invalid outputs miss their gold
class and are separate from valid missed actions. Exact tools includes
all arguments. See [scoring](README.md#interpret-the-report).

## Public diagnostic readers

Use `adapters.sample(name, path, seed=42)` with local files from the
following revisions. It returns (source ID, input, target) tuples.
The caps apply to a deterministic uniform sample without replacement.
No test data goes into training. Only small invented fixtures run in CI-style
unit tests. These are input adapters, with no public benchmark scores yet.

| Name | Revision and input | Cap | Native evaluation still required |
| --- | --- | ---: | --- |
| bfcl | [Gorilla](https://github.com/ShishirPatil/gorilla/tree/6ea57973c7a6097fd7c5915698c54c17c5b1b6c8/berkeley-function-call-leaderboard/bfcl_eval/data) BFCL_v4_simple_python.json with sibling possible_answer directory | 200 | Join by ID and use official AST matching. This single-turn subset excludes multi-turn execution and abstention. |
| sgd | [SGD](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue/tree/e852981ae34990f4358979625854259302feaa78/test) test directory | 100 | Payment_1 user frames with history through the current turn. Score active intent and joint goal against state. Turns can share a dialogue. |
| clinc150 | [CLINC](https://github.com/clinc/oos-eval/tree/828f8093932c8fe6ca7936c3d2e52903b1c523de/data) data_full.json | 200 | Pool test and oos_test for sampling. Report in-scope intent accuracy and out-of-scope recall separately. |
| banking77 | [BANKING77](https://github.com/PolyAI-LDN/task-specific-datasets/tree/57ec275d8078af65b7731c2a98be812d844a6d6b/banking_data) test.csv | 100 | Exact category accuracy across native labels. |

Run public diagnostics only after Kitty. Preserve source labels and report
each task separately. Sampled results cannot substitute for official full runs.

## Sprint 2 comparison

Keep the server settings above. Download one model at a time, then run
each on an unloaded checkpoint for comparable first-call measurements.

```sh
for model in qwen3.5:4b qwen3.5:2b gemma4:e2b; do
  ollama pull "$model" || break
  python benchmark.py "$model" --schema || break
done
python compare.py
```

The [structured output request](https://docs.ollama.com/capabilities/structured-outputs)
passes the same v1 schema in the format field. All other requested settings
and messages stay fixed. Results have a -schema suffix. Check server logs
for grammar warnings and validate every answer independently. Model defaults,
templates and quantizations can differ between tags.

For the [20-case diagnostic set](CHALLENGE_GUIDE.md), pass
`--data challenge.jsonl`. Results use a `-challenge` suffix so the earlier
development summaries remain available. The first row is logged twice,
once as warmup and once as a scored case. An invalid warmup is recorded and
the full run continues so invalid outputs count in the score.

[compare.py](compare.py) checks the full input order, prompt and data hashes,
then recomputes direct scores before replaying a rules-first policy.
For a rules clarification only, consult the saved prediction. Accept a
schema- and roster-valid reimbursement candidate for offline scoring.
Otherwise preserve the clarification. Never execute a prediction.
The simulated call count measures potential traffic, with no hybrid timing
claim. No gold labels enter the policy. A plausible amount or payer can
still be wrong. The rules' narrow address pattern also misses requests
like “please Kitty settle the approved tab” and a substring like “settle”
can match a negation. Test those separately before considering any rollout.

## Local prompt comparison

Use `--prompt v1`, `--prompt v2`, or `--prompt v3` with the same model,
`--schema`, and data path. The default is v1. New runs have a prompt suffix,
so earlier summaries are preserved. The following compares all three on
the original 50, diagnostic 20, and the new development seed only.

```sh
python compare_prompts.py ministral-3:8b-instruct-2512-q4_K_M
python compare_prompts.py ministral-3:8b-instruct-2512-q4_K_M \
  --data datasets/chat/sprint3_dev.jsonl
```

The comparison checks digests, options, hashes and row order. Do not use the
provisional frozen test partition while labels are unreviewed. See
[the measured report](EXPERIMENTS.md#focused-local-prompt-comparison--2026-12-25).
