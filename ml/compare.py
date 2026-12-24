"""Compare full schema runs and replay a rules-first policy on the same outputs."""
import hashlib
import json
import math
from collections import Counter

from jsonschema import ValidationError

import benchmark as bench
import router


def hybrid(ctx, infer):
    decision = bench.rules(ctx)
    if json.loads(decision)["route"] != "clarify":
        return decision
    raw = infer(ctx)
    try:
        candidate = router.check(json.loads(raw), ctx["members"])
    except (ValidationError, ValueError, TypeError):
        return decision
    return raw if candidate["tool"] == "propose_reimbursement" else decision


def upper95(k, n):
    lo, hi = 0., 1.
    for _ in range(60):
        p = (lo + hi) / 2
        cdf = sum(math.comb(n, i)*p**i*(1-p)**(n-i) for i in range(k+1))
        if cdf > .05:
            lo = p
        else:
            hi = p
    return hi


def replay(rows, predictions, gated):
    calls, false = [], []
    def infer(ctx):
        i, output = next(predictions)
        def lookup(_):
            calls.append(i)
            return output["raw"] if output["done_reason"] == "stop" else ""
        raw = hybrid(ctx, lookup) if gated else lookup(ctx)
        try:
            pred = router.check(json.loads(raw), ctx["members"])
        except (TypeError, ValueError, ValidationError):
            return raw
        if pred["route"] == "tool" and rows[i-1]["expected"]["route"] != "tool":
            false.append((i, pred["tool"]))
        return raw

    result = router.score(rows, infer)
    return dict(result, calls=len(calls), false=false,
                upper95=upper95(result["false_tool_triggers"], result["non_tool_cases"]))


def compare(model):
    rows = router.dataset(bench.DATA)
    meta = json.loads((bench.LOCAL / f"{model}-schema.json").read_text())
    outputs = list(map(json.loads, (bench.LOCAL / f"{model}-schema.jsonl").read_text().splitlines()))[1:]
    ids = list(range(1, len(rows)+1))
    if (meta["model"] != model or not meta["constrained"] or meta["ids"] != ids
            or [o["line"] for o in outputs] != ids
            or meta["data_sha256"] != hashlib.sha256(bench.DATA.read_bytes()).hexdigest()
            or meta["prompt_sha256"] != hashlib.sha256(router.SYSTEM.encode()).hexdigest()):
        raise ValueError("Need matching complete schema run")
    print(model, Counter(o["done_reason"] for o in outputs))
    for gated in (False, True):
        result = replay(rows, enumerate(outputs, 1), gated)
        if not gated and any(result[k] != meta[k] for k in ("exact", "invalid", "missed_lines")):
            raise ValueError("Replay differs from recorded score")
        print("hybrid" if gated else "direct", json.dumps(result))


if __name__ == "__main__":
    for model in bench.MODELS:
        compare(model)
