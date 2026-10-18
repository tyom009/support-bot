import json
from pathlib import Path

from backend.router import route_message


GOLDEN_FILE = Path(__file__).parent / "golden.jsonl"

EXPECTED_ROUTES = {
    "answerable": "retrieval",
    "out_of_scope": "handoff",
    "human": "handoff"
}


test_cases = []

with open(GOLDEN_FILE, "r") as file:
    for line in file:
        test_cases.append(json.loads(line))


correct = 0
failures = []

for case in test_cases:
    question = case["question"]
    expected_route = EXPECTED_ROUTES[case["type"]]

    route_result = route_message(question)
    actual_route = route_result["route"]
    if actual_route == expected_route:
        correct += 1
    else:
        failures.append({
            "question": question,
            "type": case["type"],
            "expected": expected_route,
            "actual": actual_route
        })


total = len(test_cases)
accuracy = correct / total * 100

print("\n--- ROUTER EVALUATION ---")
print("Correct:", f"{correct}/{total}")
print("Accuracy:", f"{accuracy:.1f}%")

if failures:
    print("\nFailures:")

    for failure in failures:
        print("\nQuestion:", failure["question"])
        print("Type:", failure["type"])
        print("Expected:", failure["expected"])
        print("Actual:", failure["actual"])
else:
    print("\nNo failures.")