# Kitty · current work · 24 December 2026

Sprint 2 local model comparisons are complete on `feat/open-weight-models`.
See [the roadmap](ml/ROADMAP.md), [full results](ml/EXPERIMENTS.md), and
[benchmark guide](ml/BENCHMARKS.md). The work used 50 synthetic chats on an
M2 Pro Mac with 32 GB of memory and local Ollama 0.40.25. Paid compute was $0.

| Approach | Exact | False tools | Invalid | Warm p95 |
| --- | ---: | ---: | ---: | ---: |
| Rules | 43/50 | 0/37 | 0 | 0.008 ms |
| Qwen3.5-4B, schema | 18/50 | 6/37 | 9 | 1.98 s |
| Qwen3.5-2B, schema | 5/50 | 0/37 | 30 | 1.44 s |
| Gemma 4 E2B, schema | 8/50 | 0/37 | 15 | 747 ms |
| Rules plus Gemma, replay | 43/50 | 0/37 | 0 | Unmeasured |

The first Qwen3.5-4B JSON run scored 17/50 with six false tools. Its one
schema revision scored 18/50 with the same six false tools. All three
models missed every split amount in their schema runs. Rules missed seven
splits, so the current 43/50 result is also insufficient. The rules plus
model replays gained no exact matches. No model should route financial
actions in production from these results. The 37 negatives cannot establish
the proposed false trigger target.

Gemma's 7.5 GB download completed after retries. Installed digest
`45d11505b91d888e353859f5deeeeff3ffc9b3aa42263c00904120c53851ef96`,
quantization NVFP4. The 14 automated tests passed. Per-row predictions,
logs and weights stay in the ignored `ml/.venv` directory and are not in Git.

## Next work

1. Write annotation guidance and add independent synthetic scenario families.
   Prioritize all-member and named-person splits, references to earlier
   amounts, corrected totals, missing payers, negations and unsupported
   requests. Rotate rosters and group related paraphrases before splitting.
2. Freeze a scenario-level test partition and keep it separate from training
   and prompt changes. Review labels by hand.
3. Re-evaluate rules and any later candidate on that partition. Report
   coverage, false tools, exact amount and participants, invalid outputs,
   and latency separately. Keep authorization tests independent.

Stop the model sweep. If a later model is justified by a measured error
cluster, check its current license, runtime support and relevant evidence
before downloading. Use synthetic data and local compute only. Keep Claude
and payment actions untouched. Verify GitHub login and Git author are
`neenanaikar` before committing. Do not add AI attribution or co-author
trailers. Stay on `feat/open-weight-models`.
