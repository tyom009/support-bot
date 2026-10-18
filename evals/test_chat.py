from backend.chat import chat
from backend.pii import redact_pii


def run_test(name, condition):
    if condition:
        print(f"PASS: {name}")
        return True

    print(f"FAIL: {name}")
    return False


passed = 0
total = 0


# ---------------------------------------------------------
# Test 1: Greeting
# ---------------------------------------------------------

result = chat("Hello")

total += 1
passed += run_test(
    "Greeting -> canned",
    result["route"] == "canned"
)


# ---------------------------------------------------------
# Test 2: Out-of-scope question
# ---------------------------------------------------------

result = chat("Who won the FIFA World Cup in 2022?")

total += 1
passed += run_test(
    "Out-of-scope -> handoff",
    result["route"] == "handoff"
)


# ---------------------------------------------------------
# Test 3: Human-required action
# ---------------------------------------------------------

result = chat("I want a refund for my subscription.")

total += 1
passed += run_test(
    "Refund -> handoff",
    result["route"] == "handoff"
)


# ---------------------------------------------------------
# Test 4: Account deletion
# ---------------------------------------------------------

result = chat("Please permanently delete my account.")

total += 1
passed += run_test(
    "Account deletion -> handoff",
    result["route"] == "handoff"
)


# ---------------------------------------------------------
# Test 5: PII redaction
# ---------------------------------------------------------

message = (
    "My name is John Smith, "
    "my email is john@example.com, "
    "and my phone number is +1 555 123 4567."
)

redacted = redact_pii(message)

total += 1
passed += run_test(
    "PII redaction",
    (
        "john@example.com" not in redacted
        and "+1 555 123 4567" not in redacted
    )
)


# ---------------------------------------------------------
# Final result
# ---------------------------------------------------------

print("\n--- CHAT PIPELINE TEST ---")
print(f"Passed: {passed}/{total}")
print(f"Accuracy: {(passed / total) * 100:.1f}%")