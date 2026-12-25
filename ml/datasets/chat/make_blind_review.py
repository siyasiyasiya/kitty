"""Create a blind human review CSV without the proposed labels."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ["case_id", "split", "roster", "history", "final_message", "review_status",
          "reviewer_id", "reviewed_date", "reviewer_route", "reviewer_tool",
          "reviewer_arguments_json", "reviewer_notes"]


def main():
    output = ROOT / "sprint3_blind_review.csv"
    if output.exists():
        raise FileExistsError(f"Blind packet already exists: {output}")
    manifest = json.loads((ROOT / "sprint3_manifest.json").read_text())
    data = {split: [json.loads(line) for line in (ROOT / f"sprint3_{split}.jsonl").read_text().splitlines()]
            for split in ("dev", "test")}
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        for entry in manifest:
            ctx = data[entry["split"]][entry["line"] - 1]["input"]
            writer.writerow({
                "case_id": entry["id"], "split": entry["split"],
                "roster": json.dumps(ctx["members"], ensure_ascii=False, sort_keys=True),
                "history": " | ".join(f'{msg["sender"]}: {msg["text"]}' for msg in ctx["messages"][:-1]),
                "final_message": f'{ctx["messages"][-1]["sender"]}: {ctx["messages"][-1]["text"]}',
                "review_status": "pending",
            })
    print(f"Created {output} with {len(manifest)} cases")


if __name__ == "__main__":
    main()
