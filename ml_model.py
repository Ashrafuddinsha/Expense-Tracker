
import json
import math
import re
from pathlib import Path

MODEL_PATH = Path("models/expense_classifier.json")


def tokenize(text):
    return re.findall(r"[a-z]+", text.lower())


def load_model():
    with open(MODEL_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def predict_category(description):
    model = load_model()

    categories = model["category_counts"]
    word_counts = model["word_counts"]
    total_words = model["total_words"]
    vocabulary = model["vocabulary"]

    vocabulary_size = len(vocabulary)
    total_records = model["total_records"]

    words = tokenize(description)

    if not words:
        return "Unknown", 0.0

    scores = {}

    for category in categories:
        score = math.log(categories[category] / total_records)

        for word in words:
            count = word_counts[category].get(word, 0)

            probability = (
                (count + 1) /
                (total_words[category] + vocabulary_size)
            )

            score += math.log(probability)

        scores[category] = score

    best_category = max(scores, key=scores.get)

    max_score = max(scores.values())
    probabilities = {
        category: math.exp(score - max_score)
        for category, score in scores.items()
    }

    confidence = (
        probabilities[best_category] /
        sum(probabilities.values())
    ) * 100

    return best_category, round(confidence, 2)
if __name__ == "__main__":
    test_expenses = [
        "Swiggy food order",
        "Bus ticket",
        "Bought new shoes",
        "College textbooks",
        "Electricity bill",
        "Movie ticket",
        "Doctor consultation"
    ]

    for expense in test_expenses:
        category, confidence = predict_category(expense)

        print(
            f"{expense} -> {category} "
            f"({confidence}% confidence)"
        )