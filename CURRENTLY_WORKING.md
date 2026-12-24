# Kitty · Sprint 2 handoff · 24 December 2026

**Paused before Gemma 4 E2B.** The download, retry loop and local Ollama
server were stopped. Nothing is scheduled. Resume only when requested.

Work on `feat/open-weight-models` in `siyasiyasiya/kitty`. Verify GitHub
login and Git author are `neenanaikar` before committing. No AI attribution
or co-author trailers. Use local compute only and synthetic inputs. Leave
Claude, iMessage, payment execution and approvals untouched. Keep weights,
logs and individual predictions out of Git. Paid compute so far was $0.

## What we learned

The goal is to route group chats and extract accurate financial proposals
without triggering unwanted actions. All runs used the same 50 development
chats. See [results and failure review](ml/EXPERIMENTS.md), [run guide](ml/BENCHMARKS.md),
[roadmap](ml/ROADMAP.md) and [label definitions](ml/README.md).

| Approach | Exact | False tools | Invalid | Warm p95 |
| --- | ---: | ---: | ---: | ---: |
| Rules | 43/50 | 0/37 | 0 | 0.008 ms |
| Qwen3.5-4B JSON | 17/50 | 6/37 | 12 | 13.02 s |
| Qwen3.5-4B schema | 18/50 | 6/37 | 9 | 1.98 s |
| Qwen3.5-2B schema | 5/50 | 0/37 | 30 | 1.44 s |
| Rules with either Qwen model, replay | 43/50 | 0/37 | 0 | Unmeasured |

Rules missed seven splits. Both schema runs missed all eight amounts.
Ollama warned it approximated oneOf. Always validate the output. The
hybrid replay consulted 10 saved answers and gained no exact matches.
4B replaced one clarification with an incorrect proposal. Zero false
tools on 37 examples cannot establish release safety.

Sprint 1 baseline commit `efeea65`. Sprint 2 checkpoint `db6da78`.
The single 4B revision is spent. Gemma is the agreed independent family
comparison. No deployment, training or further model sweep is planned.

## Resume on the original Mac

M2 Pro, 32 GB, Metal, Ollama 0.40.25, Python 3.14.6. The existing
`ml/.venv` contains both Qwen schema runs. Preserve those files.
A fresh clone lacks them. On another machine follow the benchmark guide
to recreate the environment and both schema runs before comparing.
Record any digest changes separately.

From the repository root, check the branch and start the loopback server
in a dedicated terminal.

```sh
git status -sb
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 ollama serve
```

In a second terminal, run from the repository root. The Gemma download
was partially cached after network timeouts. Retry only that tag.

```sh
cd ml
export OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1
.venv/bin/python -m unittest -v &&
ollama pull gemma4:e2b &&
ollama show gemma4:e2b &&
.venv/bin/python benchmark.py gemma4:e2b --schema &&
.venv/bin/python compare.py
```

Nine benchmark tests passed at pause. The full suite still needs a rerun.
Review every false proposal, missed split and invalid response. Compare
Gemma directly and through the same rules-first replay. Record digest,
quantization, timing and sanitized results in the experiment log. Update
this handoff with the decision. Stop the foreground server with Ctrl-C.
