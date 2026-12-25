# Sprint 2 diagnostic challenge set

[challenge.jsonl](challenge.jsonl) contains 20 manually labeled fictional
chats written after reviewing the 50 development cases. The SHA-256 digest
before any model run was
`41cebee600243d07cd6431a2d27096d197fc9c090d4c7767b3df7e6960623515`.
The cases are a diagnostic set for the selected Ministral comparison. They
are not an independent estimate of release performance and must not be
used to tune a prompt before reporting the first result. No private chats
or model outputs were used to label them.

Each case has a different group and one scenario family. Lines 1–8 are
reimbursement requests with named people, cents, a corrected amount,
referenced amounts, or a subset of the roster. Lines 9–10 are supported
summary and settlement requests. Lines 11–14 lack a payer, exact amount,
participant set, or final total and require clarification. Lines 15–18
contain a negation, quotation, completed payment, or joke and should be
ignored. Lines 19–20 ask for a recurring payment or booking, which the v1
schema cannot perform and should fall back locally.

Labels follow [the v1 guide](README.md#how-to-label-a-row). A tool output is
only a candidate proposal. The application must validate every field and
require exact approval before any action. Historical payment and joke cases
are silent. Incomplete splits ask one targeted question. Unsupported actions
stay local. The dataset has no trusted card state, titles, reply targets, or
real wallet events. The settlement row only tests route selection, not
execution authorization.

Run from `ml` with the local venv. The results stay in `.venv`.

```sh
python router.py --data challenge.jsonl
python benchmark.py rules --data challenge.jsonl
python benchmark.py ministral-3:8b-instruct-2512-q4_K_M --schema --data challenge.jsonl
python benchmark.py ministral-3:8b-instruct-2512-q4_K_M --schema
```

For this comparison, use the same zero-shot prompt, native Ollama schema,
thinking disabled, temperature zero, seed 42, context 4096 and 512 output
tokens as the earlier model runs. Record digest, quantization, invalid
responses, false tools, exact arguments and latency for each dataset.
The official [Ministral 3 8B Instruct model card](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512)
lists Apache 2.0, function calling and JSON output. The [Ollama Q4_K_M tag](https://ollama.com/library/ministral-3/tags)
lists a 6.0 GB local build. Those general capabilities do not predict this
chat routing score.

The first local run scored 13/20 exact with 8/8 correct split amounts and
participant sets. It also returned four valid false tool proposals on ten
non-tool cases. See [the complete comparison](EXPERIMENTS.md#ministral-3-8b-instruct-diagnostic--2026-12-25).
