"""Check paired local prompt runs and print sanitized comparisons."""
import argparse
import hashlib
import json
from pathlib import Path

from jsonschema import ValidationError

import benchmark
import router


def summarize(model, data):
    path = Path(data).resolve()
    rows = router.dataset(path)
    suffix = f"-{path.stem}" if path != benchmark.DATA else ""
    records = []
    for version in ("v1", "v2", "v3"):
        name = model + "-schema" + suffix + (f"-prompt-{version}" if version != "v1" else "")
        report = json.loads((benchmark.LOCAL / f"{name}.json").read_text())
        logs = [json.loads(line) for line in (benchmark.LOCAL / f"{name}.jsonl").read_text().splitlines()]
        if (report["model"] != model or not report["constrained"]
                or report["ids"] != list(range(1, len(rows) + 1))
                or report["data_sha256"] != hashlib.sha256(path.read_bytes()).hexdigest()
                or report["prompt_sha256"] != hashlib.sha256(benchmark.PROMPTS[version].encode()).hexdigest()
                or [log["line"] for log in logs[1:]] != report["ids"]):
            raise ValueError(f"Unmatched run: {name}")
        false, invalid = [], []
        for row, log in zip(rows, logs[1:]):
            try:
                got = router.check(json.loads(log["raw"]), row["input"]["members"])
            except (ValueError, TypeError, ValidationError):
                invalid.append(log["line"])
                continue
            if row["expected"]["route"] != "tool" and got["route"] == "tool":
                false.append(log["line"])
        if len(false) != report["false_tool_triggers"] or len(invalid) != report["invalid"]:
            raise ValueError(f"Per-row counts do not match: {name}")
        records.append((version, report, false, invalid))
    if len({r[1]["digest"] for r in records}) != 1 or len({json.dumps(r[1]["options"], sort_keys=True) for r in records}) != 1:
        raise ValueError("Model digest or decoding options differ")
    print(path.name, "cases", len(rows), "digest", records[0][1]["digest"])
    for version, report, false, invalid in records:
        print(version, "exact", report["exact"], "false_tools", false,
              "invalid", invalid, "amount", report["amount_correct"],
              "participants", report["participant_correct"],
              "unwanted_replies", report["unwanted_replies"],
              "missed_actions", report["missed_actions"],
              "warm_p95_ms", round(report["warm_p95_ms"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=benchmark.MODELS)
    parser.add_argument("--data", type=Path, action="append", help="compare only these dataset files")
    args = parser.parse_args()
    for data in args.data or [benchmark.DATA, router.ROOT / "challenge.jsonl"]:
        summarize(args.model, data)
