
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_metrics_endpoint_returns_expected_fields():
    response = client.get("/metrics")

    assert response.status_code == 200

    data = response.json()

    assert "total_evaluations" in data
    assert "passed" in data
    assert "failed" in data
    assert "success_rate_percent" in data


def test_metrics_counts_are_consistent():
    response = client.get("/metrics")

    assert response.status_code == 200

    data = response.json()

    assert data["total_evaluations"] == data["passed"] + data["failed"]


def test_metrics_success_rate_is_valid():
    response = client.get("/metrics")

    assert response.status_code == 200

    data = response.json()
    success_rate = data["success_rate_percent"]

    assert 0 <= success_rate <= 100
