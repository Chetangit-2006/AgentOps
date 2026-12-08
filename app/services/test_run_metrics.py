
from app.db.test_run_repository import get_test_runs


def get_test_run_metrics() -> dict:
    """Calculate summary metrics from saved test runs."""
    runs = get_test_runs(limit=200)

    total_runs = len(runs)
    passed_runs = sum(1 for run in runs if run["passed"])
    failed_runs = total_runs - passed_runs

    success_rate = (
        round((passed_runs / total_runs) * 100, 2)
        if total_runs > 0
        else 0.0
    )

    return {
        "total_test_runs": total_runs,
        "passed_runs": passed_runs,
        "failed_runs": failed_runs,
        "success_rate_percent": success_rate,
    }
