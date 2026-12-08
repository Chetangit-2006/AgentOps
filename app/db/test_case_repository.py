
from app.db.database import get_connection


def create_test_case(
    name: str,
    expected: str,
    actual: str,
) -> dict:
    """Create a reusable test case and return its record."""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO test_cases (name, expected, actual)
            VALUES (?, ?, ?)
            """,
            (name.strip(), expected, actual),
        )

        row = connection.execute(
            "SELECT * FROM test_cases WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        return dict(row)


def get_test_cases(limit: int = 50) -> list[dict]:
    """Return the newest test cases first."""

    limit = max(1, min(limit, 200))

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM test_cases
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        return [dict(row) for row in rows]


def get_test_case(test_case_id: int) -> dict | None:
    """Return one test case by ID, or None if it does not exist."""

    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM test_cases WHERE id = ?",
            (test_case_id,),
        ).fetchone()

        return dict(row) if row else None


def delete_test_case(test_case_id: int) -> bool:
    """Delete a test case and report whether it existed."""

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM test_cases WHERE id = ?",
            (test_case_id,),
        )

        return cursor.rowcount > 0
