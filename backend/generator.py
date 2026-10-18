import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from pydantic import BaseModel


# --------------------------------------------------
# Environment
# --------------------------------------------------

ENV_FILE = Path(__file__).parent.parent / ".env"
load_dotenv(ENV_FILE)

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)


# --------------------------------------------------
# Gemini models
# --------------------------------------------------

PRIMARY_MODEL = "gemini-3.8-flash"
FALLBACK_MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# Approximate token pricing
# --------------------------------------------------

INPUT_PRICE_PER_MILLION = 0.75
OUTPUT_PRICE_PER_MILLION = 3.75


# --------------------------------------------------
# Structured Gemini response
# --------------------------------------------------

class GeneratedAnswer(BaseModel):
    answer: str
    sources: list[str]
    confidence: float


# --------------------------------------------------
# Build documentation context
# --------------------------------------------------

def build_context(results):
    context_parts = []

    for i, result in enumerate(results, start=1):
        context_parts.append(
            f"""SOURCE_{i}
Title: {result["title"]}
URL: {result["url"]}
Content:
{result["content"]}"""
        )

    return "\n\n".join(context_parts)


# --------------------------------------------------
# Resolve SOURCE_1, SOURCE_2...
# --------------------------------------------------

def resolve_sources(source_ids, results):
    resolved_sources = []

    for source_id in source_ids:

        if not source_id.startswith("SOURCE_"):
            continue

        try:
            source_number = int(
                source_id.split("_")[1]
            )
        except (ValueError, IndexError):
            continue

        if (
            source_number < 1
            or source_number > len(results)
        ):
            continue

        result = results[source_number - 1]

        resolved_sources.append(
            {
                "title": result["title"],
                "url": result["url"],
            }
        )

    return resolved_sources


# --------------------------------------------------
# Validate generated answer
# --------------------------------------------------

def validate_answer(
    generated,
    resolved_sources
):

    if not generated.answer.strip():
        return False

    if not resolved_sources:
        return False

    if (
        generated.confidence < 0
        or generated.confidence > 1
    ):
        return False

    return True


# --------------------------------------------------
# Prompt
# --------------------------------------------------

def build_prompt(question, context):

    return f"""
You are a customer support assistant for Plannly.

Answer the customer's question using ONLY the documentation
provided below.

Do not use outside knowledge.

If the documentation does not contain enough information to
answer the question, say that you cannot answer it from the
available documentation.

For sources, return ONLY source identifiers such as
SOURCE_1 or SOURCE_2.

Never return URLs, titles, or source names in the sources field.

CUSTOMER QUESTION:
{question}

DOCUMENTATION:
{context}
"""


# --------------------------------------------------
# Cost
# --------------------------------------------------

def calculate_cost(
    input_tokens,
    output_tokens
):

    input_cost = (
        input_tokens / 1_000_000
    ) * INPUT_PRICE_PER_MILLION

    output_cost = (
        output_tokens / 1_000_000
    ) * OUTPUT_PRICE_PER_MILLION

    return input_cost + output_cost


# --------------------------------------------------
# Call one Gemini model
# --------------------------------------------------

def call_model(
    prompt,
    model_name
):

    try:

        print(
            f"Trying Gemini model: "
            f"{model_name}"
        )

        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=GeneratedAnswer,
            ),
        )

        if response.parsed is None:
            print(
                f"{model_name} returned "
                f"no parsed response."
            )
            return None

        usage = response.usage_metadata

        if usage is not None:

            input_tokens = (
                usage.prompt_token_count or 0
            )

            output_tokens = (
                usage.candidates_token_count or 0
            )

        else:

            input_tokens = 0
            output_tokens = 0

        cost = calculate_cost(
            input_tokens,
            output_tokens
        )

        print(
            f"Gemini success: {model_name}"
        )

        return {
            "generated": response.parsed,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": cost,
            "model": model_name,
        }

    except errors.APIError as error:

        print(
            f"Gemini API error "
            f"({model_name}): {error}"
        )

        return None

    except Exception as error:

        print(
            f"Gemini unexpected error "
            f"({model_name}): {error}"
        )

        return None


# --------------------------------------------------
# Primary -> fallback
# --------------------------------------------------

def generate_once(prompt):

    result = call_model(
        prompt,
        PRIMARY_MODEL
    )

    if result is not None:
        return result

    print(
        "Primary Gemini model failed. "
        "Trying fallback..."
    )

    result = call_model(
        prompt,
        FALLBACK_MODEL
    )

    if result is not None:
        return result

    print(
        "Both Gemini models failed."
    )

    return None


# --------------------------------------------------
# Main function used by chat.py
# --------------------------------------------------

def generate_answer(
    question,
    results
):

    context = build_context(results)

    prompt = build_prompt(
        question,
        context
    )

    generation_result = generate_once(
        prompt
    )

    if generation_result is None:
        return None

    generated = (
        generation_result["generated"]
    )

    resolved_sources = resolve_sources(
        generated.sources,
        results
    )

    if not validate_answer(
        generated,
        resolved_sources
    ):

        print(
            "Gemini response failed validation."
        )

        return None

    return {
        "answer": generated.answer,
        "sources": resolved_sources,
        "confidence": generated.confidence,
        "input_tokens":
            generation_result["input_tokens"],
        "output_tokens":
            generation_result["output_tokens"],
        "cost":
            generation_result["cost"],
    }