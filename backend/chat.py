import time

from backend.router import route_message
from backend.generator import generate_answer
from backend.pii import redact_pii
from backend.logger import log_chat


CANNED_GREETING = "Hi! How can I help you with Plannly?"

HANDOFF_MESSAGE = (
    "I can't answer this reliably. "
    "I'll hand this over to human support."
)


def chat(message):
    start_time = time.perf_counter()

    # Remove PII before processing
    safe_message = redact_pii(message)

    # Decide how the message should be handled
    route_result = route_message(safe_message)

    route = route_result["route"]
    results = route_result["results"]

    if route == "canned":
        latency = time.perf_counter() - start_time

        log_chat(
            route="canned",
            llm_called=False,
            latency=latency
        )

        return {
            "route": "canned",
            "answer": CANNED_GREETING,
            "sources": [],
            "confidence": None
        }

    if route == "handoff":
        latency = time.perf_counter() - start_time

        log_chat(
            route="handoff",
            llm_called=False,
            latency=latency
        )

        return {
            "route": "handoff",
            "answer": HANDOFF_MESSAGE,
            "sources": [],
            "confidence": None
        }

    if route == "retrieval":
        generated = generate_answer(
            safe_message,
            results
        )

        if generated is None:
            latency = time.perf_counter() - start_time

            log_chat(
                route="handoff",
                llm_called=True,
                latency=latency
            )

            return {
                "route": "handoff",
                "answer": HANDOFF_MESSAGE,
                "sources": [],
                "confidence": None
            }

        latency = time.perf_counter() - start_time

        log_chat(
            route="retrieval",
            llm_called=True,
            latency=latency,
            input_tokens=generated["input_tokens"],
            output_tokens=generated["output_tokens"],
            cost=generated["cost"]
        )

        return {
            "route": "retrieval",
            "answer": generated["answer"],
            "sources": generated["sources"],
            "confidence": generated["confidence"]
        }

    latency = time.perf_counter() - start_time

    log_chat(
        route="handoff",
        llm_called=False,
        latency=latency
    )

    return {
        "route": "handoff",
        "answer": HANDOFF_MESSAGE,
        "sources": [],
        "confidence": None
    }