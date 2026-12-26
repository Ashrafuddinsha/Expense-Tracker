
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

DATA_PATH = Path("data/expenses_dataset.csv")
MODEL_PATH = Path("models/expense_classifier.json")


def tokenize(text):
    return re.findall(r"[a-z]+", text.lower())


def train_model():
    category_counts = Counter()
    word_counts = defaultdict(Counter)
    total_words = Counter()
    vocabulary = set()

    with open(DATA_PATH, "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("CSV file is empty.")

        reader.fieldnames = [
            name.strip().lower()
            for name in reader.fieldnames
        ]

        if "description" not in reader.fieldnames or "category" not in reader.fieldnames:
            raise ValueError(
                f"Invalid CSV headers: {reader.fieldnames}. "
                "Expected: description,category"
            )

        for row in reader:
            description = (row.get("description") or "").strip()
            category = (row.get("category") or "").strip()

            if not description or not category:
                continue

            category_counts[category] += 1

            for word in tokenize(description):
                word_counts[category][word] += 1
                total_words[category] += 1
                vocabulary.add(word)

    if not category_counts:
        raise ValueError("No valid training records found.")

    model = {
        "category_counts": dict(category_counts),
        "word_counts": {
            category: dict(counts)
            for category, counts in word_counts.items()
        },
        "total_words": dict(total_words),
        "vocabulary": sorted(vocabulary),
        "total_records": sum(category_counts.values())
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(MODEL_PATH, "w", encoding="utf-8") as file:
        json.dump(model, file, indent=4)

    print("Expense ML model trained successfully!")
    print("Training records:", model["total_records"])
    print("Categories:", list(category_counts.keys()))
    print("Vocabulary size:", len(vocabulary))
    print("Model saved at:", MODEL_PATH)


if __name__ == "__main__":
    train_model()
