import math

from openai import OpenAI, OpenAIError

from app.config import (
    AI_ENABLED,
    GEMINI_API_KEY,
    GEMINI_EMBEDDING_MODEL,
)


def cosine_similarity(vector_a: list, vector_b: list) -> float:
    """Calculate cosine similarity between two vectors."""

    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimensions.")

    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def evaluate_semantic_similarity(
    expected: str,
    actual: str,
    threshold: float = 0.8,
) -> dict:
    """Compare expected and actual answers using Gemini embeddings."""

    # Validate threshold.
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("Threshold must be between 0.0 and 1.0.")

    # Both answers empty.
    if not expected.strip() and not actual.strip():
        return {
            "expected": expected,
            "actual": actual,
            "passed": True,
            "score": 1.0,
            "similarity_score": 1.0,
            "evaluation_method": "semantic",
        }

    # Only one answer empty.
    if not expected.strip() or not actual.strip():
        return {
            "expected": expected,
            "actual": actual,
            "passed": False,
            "score": 0.0,
            "similarity_score": 0.0,
            "evaluation_method": "semantic",
        }

    # Check API configuration.
    if not AI_ENABLED or not GEMINI_API_KEY:
        raise RuntimeError("API key is not configured.")

    client = OpenAI(
        api_key=GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    )

    try:
        response = client.embeddings.create(
            model=GEMINI_EMBEDDING_MODEL,
            input=[expected, actual],
        )

        expected_embedding = response.data[0].embedding
        actual_embedding = response.data[1].embedding

        similarity = cosine_similarity(
            expected_embedding,
            actual_embedding,
        )

        # Convert cosine similarity to a 0–1 score.
        score = max(0.0, min(1.0, similarity))

        return {
            "expected": expected,
            "actual": actual,
            "passed": score >= threshold,
            "score": round(score, 4),
            "similarity_score": round(score, 4),
            "evaluation_method": "semantic",
        }

    except OpenAIError as exc:
        raise RuntimeError(
            f"Gemini embedding request failed: {exc}"
        ) from exc