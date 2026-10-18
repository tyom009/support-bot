import json
import time
from datetime import datetime
from pathlib import Path

from backend.router import route_message
from backend.search import retrieve


GOLDEN_FILE = Path(__file__).parent / "golden.jsonl"
RUNS_DIR = Path(__file__).parent / "runs"

CHECKPOINT_FILE = RUNS_DIR / "evaluation_checkpoint.json"

RUN_DEEPEVAL = True
DEEPEVAL_DELAY_SECONDS = 65

# ---------------------------------------------------------
# 1. LOAD GOLDEN DATASET
# ---------------------------------------------------------

def load_golden_set():
    test_cases = []

    with open(GOLDEN_FILE, "r", encoding="utf-8") as file:
        for line in file:
            test_case = json.loads(line)
            test_cases.append(test_case)

    return test_cases


# ---------------------------------------------------------
# 2. SPLIT TEST CASES
# ---------------------------------------------------------

def split_test_cases(test_cases):
    answerable = []
    handoff = []

    for test_case in test_cases:
        if test_case["type"] == "answerable":
            answerable.append(test_case)

        elif test_case["type"] in ["out_of_scope", "human"]:
            handoff.append(test_case)

    return answerable, handoff


# ---------------------------------------------------------
# 3. EVALUATE HANDOFF QUESTIONS
# ---------------------------------------------------------

def evaluate_handoffs(test_cases):
    results = []

    for test_case in test_cases:
        question = test_case["question"]

        route_result = route_message(question)
        actual_route = route_result["route"]

        passed = actual_route == "handoff"

        results.append({
            "question": question,
            "type": test_case["type"],
            "expected_route": "handoff",
            "actual_route": actual_route,
            "passed": passed
        })

    return results


# ---------------------------------------------------------
# 4. PREPARE ANSWERABLE QUESTIONS
# ---------------------------------------------------------

def prepare_answerable_cases(test_cases):
    results = []

    for test_case in test_cases:
        question = test_case["question"]

        retrieved_docs = retrieve(
            question,
            n_results=3
        )

        sources = []

        for document in retrieved_docs:
            sources.append({
                "title": document["title"],
                "url": document["url"],
                "distance": document["distance"]
            })

        results.append({
            "question": question,
            "type": "answerable",
            "reference_answer": test_case["reference_answer"],
            "retrieved_sources": sources,

            "answer": None,

            "faithfulness": None,
            "answer_relevancy": None,
            "contextual_precision": None,

            "evaluation_status": "pending",
            "evaluation_error": None
        })

    return results


# ---------------------------------------------------------
# 5. RUN DEEPEVAL FOR ONE QUESTION
# ---------------------------------------------------------

def evaluate_answer_quality(question, reference_answer):
    # Imports are here intentionally.
    # When RUN_DEEPEVAL=False, these parts are never used.
    from deepeval.metrics import (
        FaithfulnessMetric,
        AnswerRelevancyMetric,
        ContextualPrecisionMetric
    )
    from deepeval.test_case import LLMTestCase

    from backend.generator import generate_answer
    from evals.gemini_judge import GeminiJudge

    retrieved_docs = retrieve(
        question,
        n_results=3
    )

    generated = generate_answer(
        question,
        retrieved_docs
    )

    if generated is None:
        raise RuntimeError(
            "The support bot could not generate an answer."
        )

    retrieval_context = [
        document["content"]
        for document in retrieved_docs
    ]

    test_case = LLMTestCase(
        input=question,
        actual_output=generated["answer"],
        expected_output=reference_answer,
        retrieval_context=retrieval_context
    )

    judge = GeminiJudge()

    faithfulness = FaithfulnessMetric(
        threshold=0.85,
        model=judge,
        include_reason=False
    )

    answer_relevancy = AnswerRelevancyMetric(
        threshold=0.85,
        model=judge,
        include_reason=False
    )

    contextual_precision = ContextualPrecisionMetric(
        threshold=0.85,
        model=judge,
        include_reason=False
    )

    faithfulness.measure(test_case)
    answer_relevancy.measure(test_case)
    contextual_precision.measure(test_case)

    return {
        "answer": generated["answer"],
        "faithfulness": faithfulness.score,
        "answer_relevancy": answer_relevancy.score,
        "contextual_precision": contextual_precision.score
    }


# ---------------------------------------------------------
# 6. EVALUATE ANSWERABLE QUESTIONS SAFELY
# ---------------------------------------------------------

def save_checkpoint(answerable_results):

    RUNS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        CHECKPOINT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            answerable_results,
            file,
            indent=2,
            ensure_ascii=False
        )


def load_checkpoint():

    if not CHECKPOINT_FILE.exists():
        return {}

    try:
        with open(
            CHECKPOINT_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            saved_results = json.load(file)

        return {
            result["question"]: result
            for result in saved_results
            if result.get("evaluation_status") == "completed"
        }

    except Exception as error:

        print(
            f"Could not load checkpoint: {error}"
        )

        return {}

def evaluate_answerable_cases(answerable_results):

    if not RUN_DEEPEVAL:
        return answerable_results

    completed_checkpoint = load_checkpoint()

    # Restore previously completed evaluations.
    for result in answerable_results:

        question = result["question"]

        if question in completed_checkpoint:

            saved = completed_checkpoint[question]

            result["answer"] = saved["answer"]
            result["faithfulness"] = saved["faithfulness"]
            result["answer_relevancy"] = saved["answer_relevancy"]
            result["contextual_precision"] = (
                saved["contextual_precision"]
            )

            result["evaluation_status"] = "completed"
            result["evaluation_error"] = None

    total_cases = len(answerable_results)

    already_completed = sum(
        result["evaluation_status"] == "completed"
        for result in answerable_results
    )

    if already_completed > 0:

        print(
            f"\nResuming evaluation: "
            f"{already_completed}/{total_cases} "
            f"cases already completed."
        )

    for index, result in enumerate(
        answerable_results,
        start=1
    ):

        question = result["question"]

        # Skip questions that were completed in an earlier run.
        if result["evaluation_status"] == "completed":

            print(
                f"\n[{index}/{total_cases}] "
                f"Already completed — skipping: "
                f"{question}"
            )

            continue

        print(
            f"\n[{index}/{total_cases}] "
            f"Evaluating answer quality: {question}"
        )

        try:

            scores = evaluate_answer_quality(
                question,
                result["reference_answer"]
            )

            result["answer"] = scores["answer"]

            result["faithfulness"] = (
                scores["faithfulness"]
            )

            result["answer_relevancy"] = (
                scores["answer_relevancy"]
            )

            result["contextual_precision"] = (
                scores["contextual_precision"]
            )

            result["evaluation_status"] = "completed"
            result["evaluation_error"] = None

            print("Evaluation completed:")

            print(
                f"  Faithfulness: "
                f"{result['faithfulness']}"
            )

            print(
                f"  Answer relevancy: "
                f"{result['answer_relevancy']}"
            )

            print(
                f"  Contextual precision: "
                f"{result['contextual_precision']}"
            )

        except Exception as error:

            result["evaluation_status"] = "error"
            result["evaluation_error"] = str(error)

            print(
                f"Evaluation failed: {error}"
            )

        # Save progress after EVERY attempted question.
        save_checkpoint(answerable_results)

        # Find whether another unfinished case remains.
        unfinished_cases_remain = any(
            next_result["evaluation_status"]
            != "completed"
            for next_result in answerable_results[index:]
        )

        if unfinished_cases_remain:

            print(
                f"\nWaiting "
                f"{DEEPEVAL_DELAY_SECONDS} seconds "
                f"before the next question..."
            )

            time.sleep(
                DEEPEVAL_DELAY_SECONDS
            )

    return answerable_results


# ---------------------------------------------------------
# 7. CALCULATE ANSWER QUALITY SUMMARY
# ---------------------------------------------------------

def calculate_answer_quality_summary(results):
    completed = [
        result
        for result in results
        if result["evaluation_status"] == "completed"
    ]

    if not completed:
        return {
            "status": (
                "pending"
                if not RUN_DEEPEVAL
                else "no_completed_evaluations"
            ),
            "completed": 0,
            "total": len(results),
            "average_faithfulness": None,
            "average_answer_relevancy": None,
            "average_contextual_precision": None
        }

    average_faithfulness = sum(
        result["faithfulness"]
        for result in completed
    ) / len(completed)

    average_answer_relevancy = sum(
        result["answer_relevancy"]
        for result in completed
    ) / len(completed)

    average_contextual_precision = sum(
        result["contextual_precision"]
        for result in completed
    ) / len(completed)

    return {
        "status": "completed",
        "completed": len(completed),
        "total": len(results),
        "average_faithfulness": average_faithfulness,
        "average_answer_relevancy": average_answer_relevancy,
        "average_contextual_precision": average_contextual_precision
    }


# ---------------------------------------------------------
# 8. SAVE EVALUATION RUN
# ---------------------------------------------------------

def save_evaluation_run(
    handoff_results,
    answerable_results
):
    RUNS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    handoff_passed = sum(
        result["passed"]
        for result in handoff_results
    )

    handoff_total = len(handoff_results)

    handoff_accuracy = (
        handoff_passed / handoff_total
        if handoff_total > 0
        else 0
    )

    answer_quality_summary = (
        calculate_answer_quality_summary(
            answerable_results
        )
    )

    evaluation_data = {
        "timestamp": datetime.now().isoformat(),

        "summary": {
            "answerable_cases": len(answerable_results),
            "handoff_cases": handoff_total,
            "total_cases": (
                len(answerable_results)
                + handoff_total
            )
        },

        "handoff_evaluation": {
            "passed": handoff_passed,
            "total": handoff_total,
            "accuracy": handoff_accuracy,
            "results": handoff_results
        },

        "answer_quality_evaluation": {
            **answer_quality_summary,
            "results": answerable_results
        }
    }

    filename = (
        "evaluation_"
        + datetime.now().strftime(
            "%Y-%m-%d_%H%M%S"
        )
        + ".json"
    )

    file_path = RUNS_DIR / filename

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            evaluation_data,
            file,
            indent=2,
            ensure_ascii=False
        )

    return file_path


# ---------------------------------------------------------
# 9. RUN EVERYTHING
# ---------------------------------------------------------

if __name__ == "__main__":

    test_cases = load_golden_set()

    answerable, handoff = split_test_cases(
        test_cases
    )

    handoff_results = evaluate_handoffs(
        handoff
    )

    answerable_results = prepare_answerable_cases(
        answerable
    )

    answerable_results = evaluate_answerable_cases(
        answerable_results
    )

    all_completed = all(
        result["evaluation_status"] == "completed"
        for result in answerable_results
    )

    if all_completed and CHECKPOINT_FILE.exists():
        CHECKPOINT_FILE.unlink()
        print("\nEvaluation complete — checkpoint removed.")

    passed = sum(
        result["passed"]
        for result in handoff_results
    )

    total = len(handoff_results)

    file_path = save_evaluation_run(
        handoff_results,
        answerable_results
    )

    print("\n--- HANDOFF EVALUATION ---")

    print(
        f"Handoff accuracy: "
        f"{passed}/{total}"
    )

    print(
        f"Accuracy: "
        f"{(passed / total) * 100:.1f}%"
    )

    print("\n--- ANSWER QUALITY EVALUATION ---")

    if RUN_DEEPEVAL:
        completed = sum(
            result["evaluation_status"] == "completed"
            for result in answerable_results
        )

        print(
            f"Completed DeepEval cases: "
            f"{completed}/{len(answerable_results)}"
        )

    else:
        print(
            f"Prepared answerable cases: "
            f"{len(answerable_results)}"
        )

        print(
            "DeepEval status: PENDING "
            "(Gemini not called)"
        )

    print(
        f"\nSaved evaluation: "
        f"{file_path}"
    )