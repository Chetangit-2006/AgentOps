import json

from openai import OpenAI, OpenAIError

from app.config import (
    AI_ENABLED,
    GEMINI_API_KEY,
    GEMINI_JUDGE_MODEL,
)


def evaluate_with_ai_judge(expected: str, actual: str) -> dict:
    """
    Evaluate an AI agent's answer using Google Gemini.
    Returns a score, pass/fail result, confidence, and reasoning.
    """

    # Handle empty answers locally.
    if not actual.strip():
        return {
            "expected": expected,
            "actual": actual,
            "passed": False,
            "score": 0.0,
            "confidence": 1.0,
            "reasoning": "The actual answer is empty.",
            "evaluation_method": "ai_judge",
        }

    if not expected.strip():
        return {
            "expected": expected,
            "actual": actual,
            "passed": True,
            "score": 1.0,
            "confidence": 1.0,
            "reasoning": "No expected answer was provided.",
            "evaluation_method": "ai_judge",
        }

    if not AI_ENABLED or not GEMINI_API_KEY:
        raise RuntimeError(
            "Gemini AI is not enabled. Check GEMINI_API_KEY in your .env file."
        )

    client = OpenAI(
        api_key=GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    )

    prompt = f"""
You are an impartial AI evaluation judge.

Compare the actual answer with the expected answer.
Evaluate meaning and correctness, not just matching words.

Expected answer:
{expected}

Actual answer:
{actual}

Return ONLY valid JSON in this exact format:
{{
    "passed": true,
    "score": 0.95,
    "confidence": 0.98,
    "reasoning": "Brief explanation of the evaluation."
}}

Rules:
- score must be between 0.0 and 1.0.
- confidence must be between 0.0 and 1.0.
- passed must be true or false.
- A semantically correct answer should receive a high score.
- An incorrect or irrelevant answer should receive a low score.
- Do not reward an answer simply because it uses similar words.
"""

    try:
        response = client.chat.completions.create(
            model=GEMINI_JUDGE_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0,
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Gemini returned an empty response.")

        # Remove Markdown code fences if the model includes them.
        content = content.strip()
        if content.startswith("```"):
            content = content.replace("```json", "", 1)
            content = content.replace("```", "").strip()

        result = json.loads(content)

        score = max(0.0, min(1.0, float(result["score"])))
        confidence = max(
            0.0,
            min(1.0, float(result["confidence"])),
        )

        return {
            "expected": expected,
            "actual": actual,
            "passed": bool(result["passed"]),
            "score": score,
            "confidence": confidence,
            "reasoning": str(result["reasoning"]),
            "evaluation_method": "ai_judge",
        }

    except OpenAIError as exc:
        raise RuntimeError(
            f"Gemini API request failed: {exc}"
        ) from exc

    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise RuntimeError(
            f"Gemini returned an invalid evaluation response: {exc}"
        ) from exc