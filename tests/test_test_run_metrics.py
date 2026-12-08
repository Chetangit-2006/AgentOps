
from app.services.test_run_metrics import get_test_run_metrics


def test_test_run_metrics_returns_expected_structure(monkeypatch):
    fake_runs = [
        {"passed": True, "score": 1.0},
        {"passed": True, "score": 1.0},
        {"passed": False, "score": 0.0},
    ]

    monkeypatch.setattr(
        "app.services.test_run_metrics.get_test_runs",
        lambda limit=200: fake_runs,
    )

    result = get_test_run_metrics()

    assert result == {
        "total_test_runs": 3,
        "passed_runs": 2,
        "failed_runs": 1,
        "success_rate_percent": 66.67,
    }


def test_test_run_metrics_handles_empty_history(monkeypatch):
    monkeypatch.setattr(
        "app.services.test_run_metrics.get_test_runs",
        lambda limit=200: [],
    )

    result = get_test_run_metrics()

    assert result == {
        "total_test_runs": 0,
        "passed_runs": 0,
        "failed_runs": 0,
        "success_rate_percent": 0.0,
    }
