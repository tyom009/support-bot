from backend.intent import classify_intent
from backend.search import retrieve, is_confident

HUMAN_REQUIRED_KEYWORDS = [
    "refund",
    "delete my account",
    "delete account"
]

def route_message(message):
    message_lower = message.lower()

    for keyword in HUMAN_REQUIRED_KEYWORDS:
        if keyword in message_lower:
            return {
                "route": "handoff",
                "results": None
            }

    intent_result = classify_intent(message)
    intent = intent_result["intent"]

    if intent == "greeting":
        return {
            "route": "canned",
            "results": None
        }

    if intent == "human request":
        return {
            "route": "handoff",
            "results": None
        }

    if intent == "support question":
        results = retrieve(message, n_results=3)

        if is_confident(results):
            return {
                "route": "retrieval",
                "results": results
            }

        return {
            "route": "handoff",
            "results": None
        }

    return {
        "route": "handoff",
        "results": None
    }