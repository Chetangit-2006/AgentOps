
from app.db.database import get_connection


def get_evaluation_metrics() -> dict:
    """Calculate overall evaluation success statistics."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(passed), 0) AS passed,
                COALESCE(
                    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END),
                    0
                ) AS failed
            FROM evaluations
            """
        ).fetchone()

    total = row["total"]
    passed = row["passed"]
    failed = row["failed"]

    success_rate = (
        round((passed / total) * 100, 2)
        if total > 0
        else 0.0
    )

    return {
        "total_evaluations": total,
        "passed": passed,
        "failed": failed,
        "success_rate_percent": success_rate,
    }

def get_method_wise_metrics() -> dict:
    """Return evaluation statistics grouped by evaluation method."""

    methods = ["exact", "semantic", "ai_judge"]

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                evaluation_method,
                COUNT(*) AS total,
                COALESCE(SUM(passed), 0) AS passed,
                COALESCE(
                    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END),
                    0
                ) AS failed
            FROM evaluations
            GROUP BY evaluation_method
            """
        ).fetchall()

    metrics_by_method = {}

    for row in rows:
        total = row["total"]
        passed = row["passed"]

        metrics_by_method[row["evaluation_method"]] = {
            "total": total,
            "passed": passed,
            "failed": row["failed"],
            "success_rate_percent": (
                round((passed / total) * 100, 2)
                if total > 0
                else 0.0
            ),
        }

    return {
        method: metrics_by_method.get(
            method,
            {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "success_rate_percent": 0.0,
            },
        )
        for method in methods
    }
