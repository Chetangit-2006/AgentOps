
from app.db.database import get_connection


def save_test_run(
    test_case_id: int,
    passed: bool,
    score: float,
    expected: str,
    actual: str,
) -> dict:
    """Save a test execution result in the database."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO test_runs (
                test_case_id, passed, score, expected, actual
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                test_case_id,
                int(passed),
                score,
                expected,
                actual,
            ),
        )

        row = connection.execute(
            "SELECT * FROM test_runs WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        result = dict(row)
        result["passed"] = bool(result["passed"])
        return result


def get_test_runs(
    test_case_id: int | None = None,
    limit: int = 50,
) -> list[dict]:
    """Get recent test runs, optionally filtered by test case."""
    limit = max(1, min(limit, 200))

    with get_connection() as connection:
        if test_case_id is None:
            rows = connection.execute(
                """
                SELECT * FROM test_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT * FROM test_runs
                WHERE test_case_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (test_case_id, limit),
            ).fetchall()

        results = [dict(row) for row in rows]

        for result in results:
            result["passed"] = bool(result["passed"])

        return results
