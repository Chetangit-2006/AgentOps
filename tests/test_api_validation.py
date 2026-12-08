
import sqlite3
import uuid
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


# --------------------------------------------------
# Pagination validation
# --------------------------------------------------

def test_evaluations_rejects_invalid_limit():
    response = client.get("/evaluations?limit=0")
    assert response.status_code == 422


def test_test_cases_rejects_limit_above_200():
    response = client.get("/test-cases?limit=201")
    assert response.status_code == 422


def test_test_runs_accepts_valid_limit():
    response = client.get("/test-runs?limit=50")
    assert response.status_code == 200


# --------------------------------------------------
# Database error handling
# --------------------------------------------------

def test_database_error_returns_503_without_exposing_details():
    with patch(
        "app.main.get_evaluations",
        side_effect=sqlite3.OperationalError(
            "SECRET_DATABASE_PATH"
        ),
    ):
        response = client.get("/evaluations")

    assert response.status_code == 503
    assert response.json() == {
        "detail": (
            "A database operation could not be completed. "
            "Please try again."
        )
    }
    assert "SECRET_DATABASE_PATH" not in response.text


def test_health_check_returns_503_when_database_is_unavailable():
    with patch(
        "app.main.get_connection",
        side_effect=sqlite3.OperationalError(
            "Database unavailable"
        ),
    ):
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Service is temporarily unavailable."
    }


# --------------------------------------------------
# Evaluation request validation
# --------------------------------------------------

def test_evaluate_rejects_empty_expected_answer():
    response = client.post(
        "/evaluate",
        json={
            "expected": "",
            "actual": "Hello",
        },
    )

    assert response.status_code == 422


def test_evaluate_rejects_answer_over_20000_characters():
    response = client.post(
        "/evaluate",
        json={
            "expected": "A" * 20001,
            "actual": "A",
        },
    )

    assert response.status_code == 422


def test_evaluate_rejects_whitespace_only_answers():
    response = client.post(
        "/evaluate",
        json={
            "expected": "   ",
            "actual": "Hello",
        },
    )

    assert response.status_code == 422


# --------------------------------------------------
# Test-case request validation
# --------------------------------------------------

def test_test_case_rejects_empty_name():
    response = client.post(
        "/test-cases",
        json={
            "name": "",
            "expected": "Hello",
            "actual": "Hello",
        },
    )

    assert response.status_code == 422


def test_test_case_rejects_answer_over_20000_characters():
    response = client.post(
        "/test-cases",
        json={
            "name": "Test case",
            "expected": "A" * 20001,
            "actual": "A",
        },
    )

    assert response.status_code == 422


def test_test_case_rejects_whitespace_only_name():
    response = client.post(
        "/test-cases",
        json={
            "name": "   ",
            "expected": "Hello",
            "actual": "Hello",
        },
    )

    assert response.status_code == 422


def test_test_case_rejects_whitespace_only_answers():
    response = client.post(
        "/test-cases",
        json={
            "name": "Test case",
            "expected": "Hello",
            "actual": "   ",
        },
    )

    assert response.status_code == 422


# --------------------------------------------------
# CORS security tests
# --------------------------------------------------

def test_cors_allows_approved_origin():
    response = client.get(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
        },
    )

    assert response.status_code == 200
    assert response.headers.get(
        "access-control-allow-origin"
    ) == "http://localhost:5173"

    assert "access-control-allow-credentials" not in response.headers


def test_cors_rejects_unapproved_origin():
    response = client.get(
        "/health",
        headers={
            "Origin": "https://untrusted.example",
        },
    )

    assert "access-control-allow-origin" not in response.headers


def test_cors_rejects_unapproved_method():
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "PATCH",
        },
    )

    assert response.status_code == 400


def test_cors_rejects_unapproved_header():
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "x-unapproved-header",
        },
    )

    assert response.status_code == 400


# --------------------------------------------------
# Rate limiting tests
# --------------------------------------------------

def test_evaluate_rate_limit_returns_429_after_five_requests():
    test_client = TestClient(
        app,
        client=(f"rate-limit-{uuid.uuid4().hex}", 12345),
    )

    with patch(
        "app.main.evaluate_answer",
        return_value={
            "expected": "Hello",
            "actual": "Hello",
            "passed": True,
            "score": 1.0,
        },
    ), patch(
        "app.main.save_evaluation",
        return_value={
            "id": 1,
            "expected": "Hello",
            "actual": "Hello",
            "passed": True,
            "score": 1.0,
            "evaluation_method": "exact",
            "similarity_score": 1.0,
        },
    ):
        responses = [
            test_client.post(
                "/evaluate",
                json={
                    "expected": "Hello",
                    "actual": "Hello",
                },
            )
            for _ in range(6)
        ]

    assert all(
        response.status_code == 200
        for response in responses[:5]
    )

    assert responses[5].status_code == 429
