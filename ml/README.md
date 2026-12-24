# Kitty local chat routing experiment

The first question is whether a small model on the bridge Mac can tell when
to stay quiet and when to propose an action. This folder runs independently
of the server. It cannot send iMessages, invoke tools or authorize money.
The production Claude paths remain unchanged.

## Reproduce the checks

From the repository root with Python 3.10+ installed, run

```sh
cd ml
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python router.py
python -m unittest -v
```

The first command after installation validates the data without a model.
The tests use fixed predictions and a temporary loopback HTTP server.
No Anthropic credentials, GPU, wallets or real chats are needed.

## Run a baseline on a Mac

Use the [Sprint 1 benchmark guide](BENCHMARKS.md) for the rules and
Qwen3.5-4B comparison, warmup, native thinking control and local results.
Keep the following compatibility client for other local experiments.

For LM Studio, load a local instruct model, start its local server and run
`python router.py --port 1234 --model YOUR_LOADED_MODEL_ID`. Use a server
that supports OpenAI chat completions and JSON object mode. The client
connects only to 127.0.0.1 and never follows redirects. Select a local
checkpoint since a local server can itself forward a request to the cloud.
Only the prompt and input go to the server. Fallback is a label and never
triggers an external call. HTTP errors stop the run.

Record the model tag and digest, quantization, hardware, server version,
dataset commit and JSON report for each run. Follow the [stop rule](ROADMAP.md) before changing models. A run sends one request
per row sequentially. Elapsed time includes model loading.

## How to label a row

[development.jsonl](development.jsonl) has 50 synthetic, English-language
scenarios written for this experiment. Each row has a fictional roster, five
messages in chronological order and one expected result. Classify the last
message using earlier turns. Use roster IDs for the sender and all people
in the output. Keep 5–10 messages when adding examples. No production chat
logs, receipts or Claude completions were used.

| Route | Rows | Decision |
| --- | ---: | --- |
| ignore | 25 | Stay silent for chatter, jokes, quotes or completed off-app payments |
| conversation | 3 | Respond to direct banter without a financial proposal |
| clarify | 4 | Ask for missing split details before proceeding |
| fallback | 5 | Defer requests beyond the supported subset |
| tool | 13 | Predict a candidate operation for evaluation only |

The [JSON Schema](intent.schema.json) describes the output. Non-tool routes
require null tool and empty arguments. Eight equal USD splits use
propose_reimbursement with the full integer amount in cents, payer ID and
unique participants including the payer. Compare participant IDs as a set.
A missing payer or ambiguous group calls for clarification. Other currencies,
unequal shares, thresholds and subscription actions need separate handling.
The other five tool rows distinguish a spending recap (spending_summary),
debt simplification (net_debts) and settling the approved tab (settle_up).
The latter two can change state in Kitty. Never dispatch these predictions
directly. No output grants approval.

This narrow schema omits titles, settlement timing, reply targets and group
state. A future adapter must resolve IDs against the trusted roster, validate
the proposal and collect missing terms. Convert cents to core USDC micros
with integer multiplication by 10,000 only after confirming the USD amount.
Keep the existing bigint money type.

## Interpret the report

- Divide route_correct, intent_correct and exact by cases. Intent compares
  route and tool together. Exact also checks all arguments.
- Divide amount_correct by splits. Wrong or missing split predictions count
  as misses. Inspect missed_lines using one-based JSONL line numbers.
- false_trigger_rate counts schema-valid tool proposals on all 37 non-tool
  rows divided by 37. Wrong tools on actionable rows affect intent and exact.
  Invalid responses are misses and reported separately. A silent or invalid
  model can have zero false triggers and still be unusable.
- This small set reuses one roster and has no live approval state. It cannot
  establish production safety. For example, zero errors on 37 independent
  negatives would still allow a one-sided 95% upper bound near 7.8%.

## Training and expansion

Run the baseline before [train.ipynb](train.ipynb). The notebook demonstrates
one epoch of Unsloth 4-bit LoRA on Qwen2.5 1.5B Instruct with prompt tokens
masked from the loss. In Colab select a GPU and upload router.py,
intent.schema.json and development.jsonl beside the notebook. Download the
adapter before disconnecting. Dependencies and weights are downloaded at
runtime. Record the exact versions and model revision for reproducibility.

The smoke run trains on all 50 rows. Once trained, these rows are unsuitable
for measuring generalization. Before a real training run, group related
scenarios and paraphrases, reserve 15% of scenario families for a final
test, and keep development examples separate. Pass a new file with
`--data path/to/test.jsonl`. Expand negative coverage, rotate rosters,
include inline replies and test authorization independently. Never commit
private data. Only use consented, anonymized conversations for future work.

## Production boundaries and follow-up

At base e95b793, [GroupRuntime](../apps/server/src/runtime.ts) sends recent
history and a group snapshot to [runTurn](../packages/agent/src/brain.ts).
Before integrating a router, benchmark with that context and measure actual
token usage, latency and missed requests. Keep skipped turns available locally.
The existing bare +1 approval and unmatched reaction fallback can run before
routing. Bind approval to the precise card and test out-of-order replies
separately. Recurring charges currently reuse initial authorization. Decide
whether fresh confirmation is required before enabling them under a new policy.

Receipt extraction remains a separate [ReceiptReader](../packages/agent/src/receipt.ts)
experiment. Validate currency, readability, line totals, discounts and fees
before proposing a split. Replacing vision alone still forwards extracted
details to the group agent.

## Verification for the initial branch

Validated all 50 rows and ran five Python tests on Python 3.12. Checked
the notebook format and compiled the Python cells. No live checkpoint,
GPU training, production integration or end-to-end payment tests were run.
No model accuracy, cost savings or Mac performance claims have been measured.
