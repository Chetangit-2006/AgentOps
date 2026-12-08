
import sqlite3
from contextlib import contextmanager
from pathlib import Path

# Project root directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# SQLite database file.
DATABASE_PATH = PROJECT_ROOT / "agentops.db"


@contextmanager
def get_connection():
    """
    Provide a safely managed SQLite connection.

    - Commits successful transactions.
    - Rolls back failed transactions.
    - Always closes the connection.
    """

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10,
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():
    """Create tables and safely upgrade existing database columns."""

    with get_connection() as connection:

        # Store answer evaluation results.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expected TEXT NOT NULL,
                actual TEXT NOT NULL,
                passed INTEGER NOT NULL,
                score REAL NOT NULL,
                evaluation_method TEXT NOT NULL DEFAULT 'exact',
                similarity_score REAL NOT NULL DEFAULT 0.0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Safely upgrade older evaluations tables.
        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(evaluations)"
            ).fetchall()
        }

        if "evaluation_method" not in columns:
            connection.execute(
                """
                ALTER TABLE evaluations
                ADD COLUMN evaluation_method TEXT NOT NULL DEFAULT 'exact'
                """
            )

        if "similarity_score" not in columns:
            connection.execute(
                """
                ALTER TABLE evaluations
                ADD COLUMN similarity_score REAL NOT NULL DEFAULT 0.0
                """
            )

        # Store reusable test cases.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS test_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                expected TEXT NOT NULL,
                actual TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Store every execution result for a test case.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS test_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_case_id INTEGER NOT NULL,
                passed INTEGER NOT NULL,
                score REAL NOT NULL,
                expected TEXT NOT NULL,
                actual TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (test_case_id)
                    REFERENCES test_cases(id)
                    ON DELETE CASCADE
            )
            """
        )
