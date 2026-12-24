"""Read local public diagnostics, keeping native targets separate from prompts."""
import csv
import json
import random
from pathlib import Path

LIMITS = {"bfcl": 200, "sgd": 100, "clinc150": 200, "banking77": 100}


def records(name, path):
    path = Path(path)
    if name == "banking77":
        with path.open(newline="", encoding="utf-8") as f:
            for i, row in enumerate(csv.DictReader(f)):
                yield str(i), row["text"], row["category"]
    elif name == "clinc150":
        data = json.loads(path.read_text())
        for split in ("test", "oos_test"):
            for i, (text, label) in enumerate(data[split]):
                yield f"{split}/{i}", text, label
    elif name == "sgd":
        for file in sorted(path.glob("dialogues_*.json")):
            for dialog in json.loads(file.read_text()):
                history = []
                for i, turn in enumerate(dialog["turns"]):
                    history.append((turn["speaker"], turn["utterance"]))
                    if turn["speaker"] == "USER":
                        for frame in turn["frames"]:
                            if frame["service"] == "Payment_1":
                                yield f'{dialog["dialogue_id"]}/{i}', history.copy(), frame["state"]
    elif name == "bfcl":
        answers = {r["id"]: r["ground_truth"] for r in map(
            json.loads, (path.parent / "possible_answer" / path.name).read_text().splitlines())}
        for row in map(json.loads, path.read_text().splitlines()):
            yield row["id"], (row["question"], row["function"]), answers[row["id"]]
    else:
        raise ValueError(name)


def sample(name, path, seed=42):
    rows = list(records(name, path))
    if not rows or len(set(r[0] for r in rows)) != len(rows):
        raise ValueError("Missing or duplicate sample IDs")
    return random.Random(seed).sample(rows, min(len(rows), LIMITS[name]))
