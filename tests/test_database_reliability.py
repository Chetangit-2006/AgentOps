
import sqlite3

import pytest

from app.db import database


def test_connection_closes_after_context():
    with database.get_connection() as connection:
        connection.execute("SELECT 1")
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1

    with pytest.raises(sqlite3.ProgrammingError):
        connection.execute("SELECT 1")


def test_failed_transaction_rolls_back(tmp_path, monkeypatch):
    test_db = tmp_path / "rollback_test.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    with database.get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE rollback_test (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE
            )
            """
        )

    with pytest.raises(sqlite3.IntegrityError):
        with database.get_connection() as connection:
            connection.execute(
                "INSERT INTO rollback_test (name) VALUES (?)",
                ("AgentOps",),
            )
            connection.execute(
                "INSERT INTO rollback_test (name) VALUES (?)",
                ("AgentOps",),
            )

    with database.get_connection() as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM rollback_test"
        ).fetchone()[0]

    assert count == 0


def test_foreign_key_cascade_deletion(tmp_path, monkeypatch):
    test_db = tmp_path / "cascade_test.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    database.initialize_database()

    with database.get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO test_cases (name, expected, actual)
            VALUES (?, ?, ?)
            """,
            ("Cascade test", "Expected", "Actual"),
        )
        test_case_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO test_runs (
                test_case_id, passed, score, expected, actual
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (test_case_id, 1, 1.0, "Expected", "Actual"),
        )

    with database.get_connection() as connection:
        connection.execute(
            "DELETE FROM test_cases WHERE id = ?",
            (test_case_id,),
        )

        remaining_runs = connection.execute(
            "SELECT COUNT(*) FROM test_runs WHERE test_case_id = ?",
            (test_case_id,),
        ).fetchone()[0]

    assert remaining_runs == 0
