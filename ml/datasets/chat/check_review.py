"""Validate reviewer edits without changing frozen labels or data."""
import csv
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from router import check, dataset

ROOT = Path(__file__).resolve().parent
STATUSES = {"pending", "accepted", "corrected", "unclear"}


def main():
    manifest = json.loads((ROOT / "sprint3_manifest.json").read_text())
    files = {split: dataset(ROOT / f"sprint3_{split}.jsonl") for split in ("dev", "test")}
    entries = {entry["id"]: entry for entry in manifest}
    cases = {entry["id"]: files[entry["split"]][entry["line"] - 1]
             for entry in manifest}
    with (ROOT / "sprint3_review.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    ids = [row["case_id"] for row in rows]
    if len(ids) != len(cases) or len(set(ids)) != len(ids) or set(ids) != set(cases):
        raise ValueError("Review CSV IDs must match frozen manifest exactly")
    counts = Counter()
    for row in rows:
        case = cases[row["case_id"]]
        ctx, expected = case["input"], case["expected"]
        fixed = {
            "split": entries[row["case_id"]]["split"],
            "roster": json.dumps(ctx["members"], ensure_ascii=False, sort_keys=True),
            "history": " | ".join(f'{message["sender"]}: {message["text"]}'
                                  for message in ctx["messages"][:-1]),
            "final_message": f'{ctx["messages"][-1]["sender"]}: {ctx["messages"][-1]["text"]}',
            "expected_route": expected["route"],
            "expected_tool": expected["tool"] or "",
            "expected_arguments_json": json.dumps(expected["arguments"], sort_keys=True),
        }
        if any(row[name] != value for name, value in fixed.items()):
            raise ValueError(f'{row["case_id"]}: source columns differ from frozen data')
        status = row["review_status"].strip().lower()
        if status not in STATUSES:
            raise ValueError(f'{row["case_id"]}: unknown review status')
        counts[status] += 1
        if status != "pending" and (not row["reviewer_id"].strip() or not row["reviewed_date"].strip()):
            raise ValueError(f'{row["case_id"]}: reviewer ID and review date are required')
        if status != "pending":
            date.fromisoformat(row["reviewed_date"].strip())
        if status == "corrected":
            route = row["reviewer_route"].strip()
            tool = row["reviewer_tool"].strip() or None
            args = json.loads(row["reviewer_arguments_json"] or "{}")
            check({"route": route, "tool": tool, "arguments": args},
                  cases[row["case_id"]]["input"]["members"])
            if not row["reviewer_notes"].strip():
                raise ValueError(f'{row["case_id"]}: corrected label needs a reason')
        if status == "unclear" and not row["reviewer_notes"].strip():
            raise ValueError(f'{row["case_id"]}: unclear label needs a question')
    print(dict(counts))
    if counts["pending"] or counts["unclear"]:
        print("Human review and adjudication remain open")
    else:
        print("All labels reviewed; adjudicate corrections before changing frozen files")


if __name__ == "__main__":
    main()
