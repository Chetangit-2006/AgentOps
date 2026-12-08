
# AgentOps: Basic deterministic evaluation service

def evaluate_answer(expected: str, actual: str) -> dict:
    """
    Compare an expected answer with an actual answer.
    This is a simple baseline, not an AI-based semantic evaluator.
    """

    expected_clean = expected.strip().casefold()
    actual_clean = actual.strip().casefold()

    passed = expected_clean == actual_clean

    return {
        "expected": expected,
        "actual": actual,
        "passed": passed,
        "score": 1.0 if passed else 0.0,
    }
