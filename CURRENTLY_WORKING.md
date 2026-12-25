# Kitty · current work · 25 December 2026

Work on `feat/open-weight-models`. The live Claude path is unchanged. The
local model and rules harness only scores synthetic chats and cannot execute
financial actions. The M2 Pro Mac has 32 GB of memory and runs local Ollama
0.40.25. Paid compute cost remains $0.

Read the [roadmap](ml/ROADMAP.md), [experiment log](ml/EXPERIMENTS.md),
[benchmark guide](ml/BENCHMARKS.md) and [challenge set guide](ml/CHALLENGE_GUIDE.md).

## Measured results

| Approach | Original 50 exact | Original false tools | Challenge 20 exact | Challenge false tools |
| --- | ---: | ---: | ---: | ---: |
| Rules | 43/50 | 0/37 | 10/20 | 0/10 |
| Qwen3.5-4B, schema | 18/50 | 6/37 | — | — |
| Qwen3.5-2B, schema | 5/50 | 0/37 | — | — |
| Gemma 4 E2B, schema | 8/50 | 0/37 | — | — |
| Ministral 3 8B Instruct Q4_K_M, schema | 23/50 | 6/37 | 13/20 | 4/10 |

The 20 new fictional cases were fixed before the Ministral run. They target
split extraction and abstention and were written after reviewing the first
50 chats. They are a diagnostic set, not an independent held-out test.
Ministral extracted all eight split amounts and participant sets on this
set. It also proposed financial actions on four cases that required
clarification or silence. On the original 50, it got four of eight split
amounts but made six false financial proposals. Warm p95 was 2.77 s on the
original set and 2.99 s on the challenge set. This is unsuitable for live
routing. Rules plus Ministral also produced false tools in replay.

Ministral installed digest
`1922accd5827ebe6829e536369195db25eaf664528dc66206d646ea3bb386b71`,
Q4_K_M, 6.0 GB tag. The challenge data SHA-256 is
`41cebee600243d07cd6431a2d27096d197fc9c090d4c7767b3df7e6960623515`.
The 14 automated tests passed. Predictions, logs and model weights are
ignored under `ml/.venv` or stored by Ollama and are not in Git.

## Next work

1. Write full annotation guidance, expand independent scenario families and
   rotate group membership. Separate development from a frozen scenario-level
   test partition before tuning rules or prompts.
2. Focus on abstention for missing payers, unknown participant sets, uncertain
   amounts, negations, quotes, completed payments and unsupported actions.
3. Re-evaluate rules and any justified candidate on the frozen partition.
   Report false tools and exact arguments with denominators. The 37 and 10
   negatives are too few to establish the proposed safety target.
4. Keep authorization tests separate from routing. No prediction can approve
   or execute a payment directly.

Use synthetic or consented anonymized data, local compute and the feature
branch. Check GitHub login and Git author are `neenanaikar` before commits.
Do not add AI attribution or co-author trailers. Do not spend on compute.
