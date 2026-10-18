import json
from pathlib import Path

from backend.search import retrieve, is_confident


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

GOLDEN_FILE = Path(__file__).parent / "golden.jsonl"


# ---------------------------------------------------------
# Load golden dataset
# ---------------------------------------------------------

test_cases = []

with open(GOLDEN_FILE, "r") as file:
    for line in file:
        test_cases.append(json.loads(line))


# ---------------------------------------------------------
# Test retrieval
# ---------------------------------------------------------

for case in test_cases:

    if case["type"] == "human":
        continue

    question = case["question"]

    results = retrieve(question, n_results=1)
    best_result = results[0]
    confident = is_confident(results)

    print("\nType:", case["type"])
    print("Question:", question)
    print("Best document:", best_result["title"])
    print("Distance:", best_result["distance"])
    print("Confident:", confident)