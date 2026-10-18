from backend.search import retrieve
from backend.generator import generate_answer
from evals.gemini_judge import GeminiJudge

from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
    ContextualPrecisionMetric,
)

from deepeval.test_case import LLMTestCase


question = "How do I reset my password?"

expected_answer = (
    "Use the Forgot password option on the login page. "
    "Plannly will send you a password reset link by email."
)


print("\n1. Retrieving documentation...")

results = retrieve(question, n_results=3)

retrieval_context = [
    result["content"]
    for result in results
]


print("2. Generating answer...")

generated = generate_answer(
    question,
    results,
)

if generated is None:
    raise RuntimeError(
        "Answer generation failed. Stop the test."
    )


print("\nGenerated answer:")
print(generated["answer"])


test_case = LLMTestCase(
    input=question,
    actual_output=generated["answer"],
    expected_output=expected_answer,
    retrieval_context=retrieval_context,
)


print("\n3. Starting DeepEval...")

judge = GeminiJudge()

metrics = [
    FaithfulnessMetric(
        threshold=0.85,
        model=judge,
        include_reason=False,
    ),
    AnswerRelevancyMetric(
        threshold=0.85,
        model=judge,
        include_reason=False,
    ),
    ContextualPrecisionMetric(
        threshold=0.85,
        model=judge,
        include_reason=False,
    ),
]


for metric in metrics:
    print(
        f"\nRunning {metric.__class__.__name__}..."
    )

    metric.measure(test_case)

    print(
        f"Score: {metric.score}"
    )


print("\n--- RESULT ---")

print(
    "Faithfulness:",
    metrics[0].score,
)

print(
    "Answer Relevancy:",
    metrics[1].score,
)

print(
    "Contextual Precision:",
    metrics[2].score,
)

print("\nOne-case DeepEval test completed.")