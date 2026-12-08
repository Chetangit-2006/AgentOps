
from app.services.evaluator import evaluate_answer
from app.db.test_run_repository import save_test_run


def run_test_case(test_case: dict) -> dict:
    """Execute a test case, save its result, and return the result."""

    result = evaluate_answer(
        expected=test_case["expected"],
        actual=test_case["actual"],
    )

    # Save this execution in the database.
    saved_run = save_test_run(
        test_case_id=test_case["id"],
        passed=bool(result["passed"]),
        score=float(result["score"]),
        expected=result["expected"],
        actual=result["actual"],
    )

    return {
        "run_id": saved_run["id"],
        "test_case_id": test_case["id"],
        "name": test_case["name"],
        "expected": result["expected"],
        "actual": result["actual"],
        "passed": bool(result["passed"]),
        "score": float(result["score"]),
        "created_at": saved_run["created_at"],
    }
