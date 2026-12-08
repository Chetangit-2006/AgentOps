
from app.db.database import get_connection


def save_evaluation(
    expected: str,
    actual: str,
    passed: bool,
    score: float,
    evaluation_method: str = "exact",
    similarity_score: float = 0.0,
) -> dict:
    """Save an evaluation and return its stored record."""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO evaluations (
                expected,
                actual,
                passed,
                score,
                evaluation_method,
                similarity_score
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                expected,
                actual,
                int(passed),
                score,
                evaluation_method,
                similarity_score,
            ),
        )

        row = connection.execute(
            "SELECT * FROM evaluations WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        result = dict(row)
        result["passed"] = bool(result["passed"])

        return result


def get_evaluations(limit: int = 50) -> list[dict]:
    """Return the most recent evaluations first."""

    limit = max(1, min(limit, 200))

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM evaluations
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        results = [dict(row) for row in rows]

        for result in results:
            result["passed"] = bool(result["passed"])

        return results
