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
