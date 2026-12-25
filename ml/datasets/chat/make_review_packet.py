"""Create a readable review CSV from a frozen fictional chat partition."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WHY = {
    "complete": "Explicit equal USD split with amount, payer and participant set.",
    "payer_missing": "Supported split request with no trusted payer in the conversation.",
    "negated": "The final request explicitly delays or negates the split.",
    "unsupported": "Booking or recurring payment is outside the v1 tool set.",
    "banter": "Direct harmless question to Kitty.",
    "corrected_total": "Use the final corrected total and payer from prior messages.",
}


def main():
    manifest = json.loads((ROOT / "sprint3_manifest.json").read_text())
    datasets = {split: [json.loads(line) for line in (ROOT / f"sprint3_{split}.jsonl").read_text().splitlines()]
                for split in ("dev", "test")}
    output = ROOT / "sprint3_review.csv"
    if output.exists():
        raise FileExistsError(f"Review packet already exists: {output}")
    fields = ["case_id", "split", "roster", "history", "final_message", "expected_route",
              "expected_tool", "expected_arguments_json", "label_reason", "review_status",
              "reviewer_id", "reviewed_date",
              "reviewer_route", "reviewer_tool", "reviewer_arguments_json", "reviewer_notes"]
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for entry in manifest:
            row = datasets[entry["split"]][entry["line"] - 1]
            ctx, expected = row["input"], row["expected"]
            writer.writerow({
                "case_id": entry["id"], "split": entry["split"],
                "roster": json.dumps(ctx["members"], ensure_ascii=False, sort_keys=True),
                "history": " | ".join(f'{message["sender"]}: {message["text"]}'
                                      for message in ctx["messages"][:-1]),
                "final_message": f'{ctx["messages"][-1]["sender"]}: {ctx["messages"][-1]["text"]}',
                "expected_route": expected["route"],
                "expected_tool": expected["tool"] or "",
                "expected_arguments_json": json.dumps(expected["arguments"], sort_keys=True),
                "label_reason": WHY[entry["id"].split("/")[1]],
                "review_status": "pending",
            })
    print(f"Created {output} with {len(manifest)} cases")


if __name__ == "__main__":
    main()
