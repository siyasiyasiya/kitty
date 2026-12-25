"""Validate blind review entries and report label disagreements when complete."""
import csv
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from router import check, dataset

ROOT = Path(__file__).resolve().parent


def main():
    manifest = json.loads((ROOT / "sprint3_manifest.json").read_text())
    datasets = {split: dataset(ROOT / f"sprint3_{split}.jsonl") for split in ("dev", "test")}
    cases = {entry["id"]: (entry, datasets[entry["split"]][entry["line"] - 1])
             for entry in manifest}
    with (ROOT / "sprint3_blind_review.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    ids = [row["case_id"] for row in rows]
    if len(ids) != len(cases) or len(set(ids)) != len(ids) or set(ids) != set(cases):
        raise ValueError("Blind review IDs must match the frozen manifest")
    counts = Counter()
    disagreements = []
    for row in rows:
        entry, case = cases[row["case_id"]]
        ctx = case["input"]
        fixed = {
            "split": entry["split"],
            "roster": json.dumps(ctx["members"], ensure_ascii=False, sort_keys=True),
            "history": " | ".join(f'{msg["sender"]}: {msg["text"]}' for msg in ctx["messages"][:-1]),
            "final_message": f'{ctx["messages"][-1]["sender"]}: {ctx["messages"][-1]["text"]}',
        }
        if any(row[name] != value for name, value in fixed.items()):
            raise ValueError(f'{row["case_id"]}: context differs from frozen data')
        status = row["review_status"].strip().lower()
        if status not in {"pending", "reviewed", "unclear"}:
            raise ValueError(f'{row["case_id"]}: invalid status')
        counts[status] += 1
        if status == "pending":
            continue
        if not row["reviewer_id"].strip() or not row["reviewed_date"].strip():
            raise ValueError(f'{row["case_id"]}: reviewer and date required')
        date.fromisoformat(row["reviewed_date"].strip())
        if status == "unclear":
            if not row["reviewer_notes"].strip():
                raise ValueError(f'{row["case_id"]}: unresolved question required')
            continue
        proposed = {
            "route": row["reviewer_route"].strip(),
            "tool": row["reviewer_tool"].strip() or None,
            "arguments": json.loads(row["reviewer_arguments_json"] or "{}"),
        }
        check(proposed, ctx["members"])
        if proposed != case["expected"]:
            disagreements.append(row["case_id"])
    print(dict(counts))
    if counts["pending"] or counts["unclear"]:
        print("Blind review remains open; no final agreement score")
    else:
        print(f"Disagreements to adjudicate: {len(disagreements)}")
        for item in disagreements:
            print(item)


if __name__ == "__main__":
    main()
