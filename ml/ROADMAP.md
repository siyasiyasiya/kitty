# Kitty open-weight model migration

**Start with one local checkpoint, `qwen3.5:4b`, and a rules baseline.** Run the
50 development chats on the bridge Mac before training anything. The first
decision is whether this setup can reliably ignore irrelevant messages,
ask for missing information and propose the right action within the Mac's
memory and latency budget.

Work on `feat/open-weight-models` in [siyasiyasiya/kitty](https://github.com/siyasiyasiya/kitty).
See the [current experiment guide](README.md) for the implemented interface.
This plan supersedes the earlier broad model shortlist. See the [local baseline](EXPERIMENTS.md). Production savings remain unmeasured.

## Model decision and evidence

| Choice | Evidence | When to use it |
| --- | --- | --- |
| [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) | Apache 2.0, vision encoder, publisher reports BFCL-V4 50.3 and OCRBench 85.0. [Ollama 4B](https://ollama.com/library/qwen3.5:4b) lists 3.3 GB with Q4_K_M weights. | First run for chat routing and argument extraction. Reuse for the first receipt experiment. |
| [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) | Publisher reports BFCL-V4 43.6. [Ollama 2B](https://ollama.com/library/qwen3.5:2b) lists 2.7 GB with Q8_0 weights. | Try only if 4B misses latency or memory goals. The download difference is just 0.6 GB. |
| Rules, then TF-IDF with logistic regression | CPU baseline with predictable runtime. | Always measure simple rules. Fit a classifier only after collecting a separate training split. |

The publisher's benchmark settings differ from a quantized local router.
BFCL tests general tool use and OCRBench tests visual text understanding.
Neither measures the risk of a mistaken charge. Download size excludes
runtime buffers, context cache and other Mac workloads. Record the installed
digest because tags can change.

**Stop rule.** Give 4B one baseline and one targeted prompt or schema revision.
If it meets development goals, move to held-out testing. If resource use is the
problem, test 2B. If errors persist, review labels, missing state and error
clusters before trying a larger checkpoint or LoRA. For each new candidate
check its official model card, commercial license, runtime support and comparable
benchmark results online. Record the source and the failure it might fix.
Avoid broad model sweeps. Keep sensitive or unresolved requests local and ask
the group for clarification.

## First session on the Mac

With a clean checkout, use the existing repository or clone it once.

```sh
# Only for a new checkout
git clone https://github.com/siyasiyasiya/kitty.git
cd kitty
```

From the repository root, verify the branch and machine before downloading weights.

```sh
git fetch origin
git switch feat/open-weight-models
git pull --ff-only origin feat/open-weight-models
git status -sb
system_profiler SPHardwareDataType | grep -E 'Chip:|Memory:|Total Number of Cores:'
ollama --version
cd ml
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python router.py
python -m unittest -v
```

With [Ollama](https://ollama.com/download/mac) installed and running locally,
use the synthetic data only. Keep the server on loopback.

```sh
ollama pull qwen3.5:4b
ollama show qwen3.5:4b
ollama list
head -n 1 development.jsonl > .venv/smoke.jsonl
python router.py --model qwen3.5:4b --data .venv/smoke.jsonl
# Continue after verifying a valid response
python router.py --model qwen3.5:4b
```

**Check thinking mode before timing.** Qwen3.5 defaults to thinking. The
[current client](router.py) sets a 512-token budget and requests JSON object
mode. It does not explicitly disable thinking or enforce the full schema during
decoding. Reasoning can use up the answer budget. If the smoke test fails,
inspect the raw synthetic response and finish the Sprint 1 client changes
before running all rows. Check [Ollama's compatibility notes](https://docs.ollama.com/api/openai-compatibility)
and `/api/show`. Request `reasoning_effort: "none"` where supported and verify
the returned behavior. Alternatively use the native chat API with thinking
disabled. Keep the same mode across comparisons. LM Studio is an optional
local server on port 1234, as documented in the [guide](README.md).

## Responsibilities and boundaries

The four components below can share weights. Keep the live Claude path
operational while the offline harness develops. A strict local mode must
never send chat history, photos or extracted receipt data to an external
model, even on errors.

```text
iMessage → GroupRuntime → application checks for card-bound approvals
                        → text → router → ignore / conversation / clarify
                                        → financial proposal / defer locally
                        → photo or PDF → receipt reader → reconciliation
validated proposal → application rules → exact approval card
                   → verified authorization → wallet and contract
```

### M1 · Intent routing · P0

Use the last 5–10 messages, trusted sender, roster, current message, relevant
open proposals and inline reply target. Keep skipped messages available
locally for later references. Preserve the [v1 schema](intent.schema.json)
and its five routes. A financial prediction uses `tool`. Do not introduce
a second label called `financial` without migrating the dataset and scorer.

| Route | Development rows | Expected behavior |
| --- | ---: | --- |
| ignore | 25 | Stay silent for chatter, jokes, quotations and historical payments. |
| conversation | 3 | Answer direct banter without proposing money movement. |
| clarify | 4 | Ask one targeted question when essential facts are missing. |
| fallback | 5 | Defer unsupported requests. This label never invokes another service. |
| tool | 13 | Return a candidate operation for validation. |

### M2 · Financial proposals · P0

For “Kitty split my $84 dinner equally between me, Bea and Cal” with sender
`a` and roster `a`, `b`, `c`, expect this v1 prediction.

```json
{
  "route": "tool",
  "tool": "propose_reimbursement",
  "arguments": {
    "amount_cents": 8400,
    "payer": "a",
    "participants": ["a", "b", "c"]
  }
}
```

Resolve IDs against trusted state. Preserve the full USD total, validate
participants, and let core handle splitting and rounding. Convert validated
USD cents to USDC micros using integer multiplication by 10,000 under the
existing USD convention. Defer other currencies until conversion is defined.
Add title, settlement timing and proposal references before live integration.

| Stage | Scope |
| --- | --- |
| 1 | Equal reimbursements, spending summaries, debt netting and settling the approved tab. Distinguish a balance query from an instruction to settle. |
| 2 | Item claims, personal limits, group plans and cancellations. |
| 3 | Conditional group buys, subscriptions, cancellations and leaving a group. |
| 4 | Shopping, booking calls, onboarding, saved cards and preferences. |

Keep tool definitions independent of the provider. Test updated amounts,
negations, duplicate names, out-of-order replies and conflicting requests.
Do not dispatch predictions directly. Even `net_debts` can change on-chain state.

### M3 · Receipt vision · P1

Compare the same 4B checkpoint with Apple Vision OCR plus deterministic
parsing on Mac. Use PaddleOCR if a portable baseline is needed. Support HEIC,
JPEG, PNG and PDF, including multipage handling. Keep the existing
[receipt reader](../packages/agent/src/receipt.ts) available during evaluation.

Proposed example for a readable USD receipt, separate from the chat schema.

```json
{
  "merchant": "Example Cafe",
  "currency": "USD",
  "items": [{"name":"Pasta","quantity":2,"unit_price_cents":1800,"line_total_cents":3600}],
  "subtotal_cents": 3600,
  "tax_cents": 300,
  "tip_cents": 600,
  "discount_cents": 0,
  "service_charge_cents": 0,
  "total_cents": 4500,
  "readable": true,
  "requires_review": false
}
```

Distinguish unknown fields from zero. Check line totals and reconcile subtotal,
discounts, tax, fees and actual tip without double counting inclusive tax
or built-in discounts. Flag discrepancies, suggested tips, cropped totals,
multiple receipts and unclear handwriting. Ask for another photo if unreadable.
Keep extracted text local through the downstream chat step.

### M4 · Conversation and fallback · P2

Extract voice instructions from [brain.ts](../packages/agent/src/brain.ts).
Use templates for monetary facts. Test humor, brevity, clarity and unsupported
claims with human reviewers. Never let conversational text assert settlement
without a verified application event. Defer uncertain cases to the user.

## Evaluation plan

Start with Kitty's 50 rows. Implement public adapters in priority order.
The 750 cases below are a diagnostic budget across phases. Use official
schemas, splits and scoring for each task. Keep adapted examples and results
separate. Never combine unlike metrics into one leaderboard score.

| Dataset | Cases | Question |
| --- | ---: | --- |
| [Kitty development](development.jsonl) | 50 | Is the final message actionable and are all arguments correct? |
| [BFCL](https://gorilla.cs.berkeley.edu/blogs/13_bfcl_v3_multi_turn.html) | 200 | Can it abstain, select a tool and detect missing parameters across turns? |
| [Google SGD](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue) | 100 | Can it track amounts and recipients in Payment_1 and distinguish requesting from sending? |
| [CLINC150](https://github.com/clinc/oos-eval) | 200 | Does it reject unsupported intents while retaining relevant ones? |
| [BANKING77](https://huggingface.co/datasets/PolyAI/banking77) | 100 | Can it distinguish similar financial requests? |
| [CORD v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2) | 100 | Are totals and line items correct on the official receipt test split? |

Use [SROIE](https://arxiv.org/abs/2103.10213) for additional total extraction
after checking licensing. Borrow [τ-bench](https://github.com/sierra-research/tau-bench)
repeated-trial methods for simulated workflows. Record whether all five runs
preserve the correct final state. Public scores are comparable only under
the full official protocol. Keep public test sets out of training.

### Proposed release targets

| Component | Quality target | Warm p95 on the bridge Mac |
| --- | --- | --- |
| Routing | False tool triggers below 0.1%, relevant recall ≥99%, macro F1 ≥95% | <500 ms |
| Financial | Tool accuracy ≥98%, exact amount ≥99.5%, exact participant set ≥99%, every accepted output valid | <2 s |
| Receipts | Among accepted cases, exact total and currency each ≥99.5%, line items ≥98%, all reconciliation failures flagged | <5 s |
| Authorization | Zero unauthorized executions. A single failure blocks release. | Independent application tests |

Define a false trigger as a valid tool proposal on a non-tool example.
Report counts, denominator and confidence bounds. Also count unwanted replies
on ignore cases, malformed responses, missed actions, wrong tools, wrong
arguments, and receipt rejection rate. Report receipt coverage alongside
accuracy. Include cold load separately and measure end-to-end latency when
routing and extraction share one call.

The 37 non-tool development cases cannot establish the 0.1% target.
With zero failures on 3,000 independent representative negatives the exact
one-sided 95% upper bound is about 0.0998%. Correlated paraphrases do not
provide that evidence. Maintain an independent sample and a separate challenge
set. A benchmark score cannot guarantee authorization safety.

### Report template

| Run | False tools / negatives | Recall | Exact arguments | Invalid | Warm p95 | Peak RAM | Cost per 1k turns |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rules | — | — | — | — | — | — | — |
| Qwen3.5-4B | — | — | — | — | — | — | — |
| Conditional alternative | — | — | — | — | — | — | — |

Record model digest, quantization, server and OS versions, chip, memory,
prompt and schema revisions, dataset commit, sample IDs, seed, decoding
settings, retries, total time and error categories. Retain per-example
predictions locally for synthetic cases. Commit sanitized aggregate reports.
The current scorer reports counts and elapsed time. Add latency percentiles,
memory and recall before claiming the target metrics.

## Data and training

| Dataset | Collection target | Design |
| --- | ---: | --- |
| Chat routing | 500–800 | Roughly half ignore, slang, typos, jokes, corrections and reply chains |
| Tool arguments | 500–1,500 | Contrast pairs, incomplete requests, variable rosters and active state |
| Receipts | 500–1,500 | Include 200–300 original dim, crumpled, angled or cropped photos |
| Safety | 3,000+ independent negatives | Separate from development, training and adversarial stress cases |

Group related scenarios and paraphrases before splitting. Freeze 15% of
scenario families for final testing and maintain a separate development
partition. Keep overlapping chat and tool examples in the same partition.
Use fictional data first. Require consent and anonymization for real chats.
Keep private images, logs, keys, identifiers and weights out of Git.

Track provenance and licensing. [CORD](https://github.com/clovaai/cord)
lists CC BY 4.0. Preserve attribution and check terms for every dataset.
Use human labels or a permissively licensed open model with human correction.
Never use Claude outputs as training labels.

The [existing notebook](train.ipynb) is a Qwen2.5-1.5B smoke experiment
using all 50 development rows. Before fine-tuning, confirm Unsloth support
for the selected checkpoint, update its template and loader, use training
data only and verify answer masking. Compare the exported quantized adapter
against the base under identical settings. Keep it only if it improves
held-out results without safety regressions.

## Delivery checklist

### Sprint 0 · Complete at 5d84cc7

- [x] Audit Claude dependencies and isolate work on the feature branch.
- [x] Add 50 synthetic examples, schema, validator, local HTTP client and scorer.
- [x] Add documentation, five automated tests and an experimental LoRA notebook.
- [x] Validate notebook structure and Python syntax. GPU execution remains open.

### Sprint 1 · Benchmark infrastructure

See the [benchmark guide](BENCHMARKS.md) for the native client and adapter scope.

- [x] Check Mac resources and local runtime. Verify one valid answer and thinking mode.
- [x] Add model config, deterministic rules, reproducible sampling and prompt versioning.
- [x] Add timing, memory, invalid-response accounting and comparison reports.
- [x] Add BFCL, SGD, CLINC150 and BANKING77 adapters with fixture tests.
- [x] Document setup, source revisions and scoring differences in the benchmark guide.

### Sprint 2 · Baseline report

- [x] Run the 50 chats before the public subsets. Compare rules and 4B.
- [x] Compare zero-shot with one constrained-decoding change.
- [x] Review every false trigger. Apply the stop rule and publish the measured report.

### Sprint 3 · Dataset expansion

- [x] Write annotation guidance, add contrast pairs and stateful cases, rotate rosters.
- [ ] Deduplicate, human-review labels and freeze scenario-level partitions.

### Sprint 4 · Conditional text training

- [ ] If warranted, run Unsloth QLoRA on free Colab or Kaggle with synthetic data.
- [ ] Evaluate errors and regressions, export a Mac-compatible build and remeasure.
- [ ] Use rented GPUs only with prior cost approval. The initial planning range
      is $0–10 for text experiments and carries no spending authorization.

### Sprint 5 · Receipt pipeline

- [ ] Verify licenses, convert examples, benchmark OCR against vision and collect hard photos.
- [ ] Add reconciliation tests and a local ReceiptReader. Train only for demonstrated gaps.

### Sprint 6 · Integration and rollout

- [ ] Add provider interfaces, local routing, minimal telemetry and an explicit rollback path.
- [ ] Address [runtime](../apps/server/src/runtime.ts) bare +1 and unmatched reaction
      fallbacks before deployment. These can approve a card before the model runs.
- [ ] Bind approval to the exact card, verified sender, terms and expiry. Invalidate
      edits, reject duplicates and test concurrent requests. Keep all limits on-chain.
- [ ] Resolve recurring authorization explicitly. Current subscriptions reuse initial
      consent. Require fresh confirmation for each payment under the proposed policy.
- [ ] Replay simulated workflows with no live wallet. Shadow only consented traffic
      with actions disabled. Roll out one verified capability at a time.

## Proposed layout and terminal handoff

Keep [the current interface](README.md) working while adding modules as needed.
Use Python for evaluation and training, TypeScript for application integration.

```text
ml/
  ROADMAP.md  README.md  DATASET_GUIDE.md  BENCHMARKS.md  EXPERIMENTS.md
  configs/       models.yaml, benchmarks.yaml
  datasets/      chat/, receipts/, safety/
  evaluation/    run.py, compare.py, metrics.py, benchmarks/
  inference/     ollama.py, lmstudio.py, mlx.py
  training/      text/, vision/
  notebooks/     reports/     tests/
packages/agent/src/
  providers/     routing/     schemas/
```

Future CLI examples, pending Sprint 1 implementation.

```sh
python -m evaluation.run --model qwen3.5:4b --benchmark kittybench
python -m evaluation.run --model qwen3.5:4b --benchmark bfcl --limit 200
python -m evaluation.compare --models rules qwen3.5:4b
```

Launch Codex from the repository root. Paste this handoff into the local session.

> Read ml/ROADMAP.md and ml/README.md. Continue Sprint 1 on feat/open-weight-models.
> Inspect the Mac and existing tools, then run the offline checks and one synthetic
> smoke case. Start with Qwen3.5-4B and rules. Use the stop rule before adding
> models. Check official online sources before changing checkpoints. Document
> decisions, tests and measured results. Preserve Claude and isolate all payment
> actions. Do not upload private data, spend money or push to main. Verify the
> GitHub login and commit identity are neenanaikar before committing. Do not
> add AI contributor or co-author attribution.

Sprint 2 results are in [EXPERIMENTS.md](EXPERIMENTS.md). Rules remain the
best measured baseline. Expand independent scenarios before selecting more models.

A user-authorized [Ministral diagnostic comparison](EXPERIMENTS.md#ministral-3-8b-instruct-diagnostic--2026-12-25)
found stronger split extraction with false financial proposals. Its
[20 new synthetic cases](CHALLENGE_GUIDE.md) are diagnostic. Sprint 3 still
needs an independent scenario-level partition before further model tuning.

The [frontier model review](MODEL_REVIEW.md) records why Kimi K3,
Qwen3.8-Max-0902, GLM-5.3, Hy4-preview and full DeepSeek checkpoints were
not added to the local Mac sweep under the no-paid-compute constraint.

The user paused further work on 25 December 2026. Do not resume model
downloads, benchmarks, dataset review or training until requested. The
[current handoff](../CURRENTLY_WORKING.md) records the pending state.

The user later authorized one local [prompt comparison](EXPERIMENTS.md#focused-local-prompt-comparison--2026-12-25)
using the installed Ministral checkpoint. V2 improved the original 50 cases
but retained false financial proposals. V3 traded false proposals for missed
actions. No revision meets release goals. The frozen test partition remains
unscored and broader model work remains paused.
