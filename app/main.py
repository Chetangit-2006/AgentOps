
import logging
import sqlite3
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.config import CORS_ORIGINS
from app.db.database import get_connection, initialize_database
from app.db.evaluation_repository import (
    save_evaluation,
    get_evaluations,
)
from app.db.test_case_repository import (
    create_test_case,
    get_test_cases,
    get_test_case,
    delete_test_case,
)
from app.db.test_run_repository import get_test_runs
from app.services.evaluator import evaluate_answer
from app.services.semantic_evaluator import evaluate_semantic_similarity
from app.services.ai_judge import evaluate_with_ai_judge
from app.services.metrics import (
    get_evaluation_metrics,
    get_method_wise_metrics,
)
from app.services.test_runner import run_test_case
from app.services.test_run_metrics import get_test_run_metrics


logger = logging.getLogger(__name__)

# -------------------- Application Setup --------------------

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="AgentOps",
    description="AI Agent Testing, Monitoring and Reliability Platform",
    version="0.1.0",
)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.exception_handler(sqlite3.Error)
async def database_exception_handler(request: Request, exc: sqlite3.Error):
    logger.error(
        "Database operation failed",
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return JSONResponse(
        status_code=503,
        content={
            "detail": "A database operation could not be completed. Please try again."
        },
    )


initialize_database()


# -------------------- Request Models --------------------

class EvaluationRequest(BaseModel):
    expected: str = Field(
        min_length=1,
        max_length=20_000,
        description="The expected answer",
    )
    actual: str = Field(
        min_length=1,
        max_length=20_000,
        description="The actual answer",
    )
    evaluation_method: Literal[
        "exact", "semantic", "ai_judge"
    ] = "exact"
    threshold: float = Field(
        default=0.80,
        ge=0.0,
        le=1.0,
        description="Minimum semantic similarity required to pass",
    )

    @field_validator("expected", "actual")
    @classmethod
    def reject_blank_answers(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Answer cannot be blank.")
        return value


class TestCaseRequest(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=100,
        description="A short name for the test case",
    )
    expected: str = Field(
        min_length=1,
        max_length=20_000,
        description="The expected answer",
    )
    actual: str = Field(
        min_length=1,
        max_length=20_000,
        description="The actual answer",
    )

    @field_validator("name", "expected", "actual")
    @classmethod
    def reject_blank_fields(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot be blank.")
        return value


# -------------------- Basic Endpoints --------------------

@app.get("/")
def root():
    return {
        "message": "Welcome to AgentOps",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health")
def health_check():
    try:
        with get_connection() as connection:
            connection.execute("SELECT 1")

    except sqlite3.Error as error:
        logger.error(
            "Health check failed: database unavailable",
            exc_info=(type(error), error, error.__traceback__),
        )

        raise HTTPException(
            status_code=503,
            detail="Service is temporarily unavailable.",
        ) from error

    return {
        "status": "healthy",
        "database": "connected",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# -------------------- Evaluation Endpoints --------------------

@app.post("/evaluate")
@limiter.limit("5/minute")
def evaluate_endpoint(
    request: Request,
    payload: EvaluationRequest,
):
    try:
        if payload.evaluation_method == "semantic":
            result = evaluate_semantic_similarity(
                expected=payload.expected,
                actual=payload.actual,
                threshold=payload.threshold,
            )

        elif payload.evaluation_method == "ai_judge":
            result = evaluate_with_ai_judge(
                expected=payload.expected,
                actual=payload.actual,
            )

        else:
            result = evaluate_answer(
                expected=payload.expected,
                actual=payload.actual,
            )

            result["evaluation_method"] = "exact"
            result["similarity_score"] = float(result["score"])

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    saved_evaluation = save_evaluation(
        expected=result["expected"],
        actual=result["actual"],
        passed=bool(result["passed"]),
        score=float(result["score"]),
        evaluation_method=result["evaluation_method"],
        similarity_score=float(
            result.get("similarity_score", result["score"])
        ),
    )

    response = dict(saved_evaluation)

    if payload.evaluation_method == "ai_judge":
        response["reasoning"] = result["reasoning"]
        response["confidence"] = result["confidence"]

    return response


@app.get("/evaluations")
def list_evaluations(
    limit: int = Query(default=50, ge=1, le=200),
):
    return {
        "evaluations": get_evaluations(limit=limit),
    }


@app.get("/metrics")
def metrics_endpoint():
    return get_evaluation_metrics()


@app.get("/analytics/methods")
def method_wise_analytics_endpoint():
    return get_method_wise_metrics()


# -------------------- Test Case Endpoints --------------------

@app.post("/test-cases")
def create_test_case_endpoint(request: TestCaseRequest):
    return create_test_case(
        name=request.name.strip(),
        expected=request.expected,
        actual=request.actual,
    )


@app.get("/test-cases")
def list_test_cases(
    limit: int = Query(default=50, ge=1, le=200),
):
    return {
        "test_cases": get_test_cases(limit=limit),
    }


@app.get("/test-cases/{test_case_id}")
def read_test_case(test_case_id: int):
    test_case = get_test_case(test_case_id)

    if test_case is None:
        raise HTTPException(
            status_code=404,
            detail="Test case not found.",
        )

    return test_case


@app.delete("/test-cases/{test_case_id}")
def remove_test_case(test_case_id: int):
    deleted = delete_test_case(test_case_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Test case not found.",
        )

    return {
        "message": "Test case deleted successfully.",
        "id": test_case_id,
    }


# -------------------- Test Execution Endpoints --------------------

@app.post("/test-cases/{test_case_id}/run")
def execute_test_case_endpoint(test_case_id: int):
    test_case = get_test_case(test_case_id)

    if test_case is None:
        raise HTTPException(
            status_code=404,
            detail="Test case not found.",
        )

    return run_test_case(test_case)


@app.get("/test-runs")
def list_test_runs(
    test_case_id: int | None = None,
    limit: int = Query(default=50, ge=1, le=200),
):
    return {
        "test_runs": get_test_runs(
            test_case_id=test_case_id,
            limit=limit,
        ),
    }


# -------------------- Test Run Metrics --------------------

@app.get("/test-run-metrics")
def test_run_metrics_endpoint():
    return get_test_run_metrics()
