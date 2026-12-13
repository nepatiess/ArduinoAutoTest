
import sqlite3

from pathlib import Path
from datetime import datetime
from contextlib import contextmanager


class DatabaseManager:

    def __init__(self, db_path=None):

        if db_path is None:
            project_root = Path(__file__).resolve().parents[2]

            db_path = (
                project_root / "data" / "autotest.db"
            )

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize_database()

    @contextmanager
    def get_connection(self):

        connection = sqlite3.connect(
            self.db_path,
            timeout=5
        )

        connection.row_factory = sqlite3.Row

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def initialize_database(self):

        with self.get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS test_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    test_id TEXT NOT NULL,
                    test_name TEXT NOT NULL,
                    expected TEXT NOT NULL,
                    measured TEXT NOT NULL,
                    passed INTEGER NOT NULL,
                    duration_ms REAL NOT NULL,
                    message TEXT,
                    source TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_test_date
                ON test_results(created_at)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_session
                ON test_results(session_id)
            """)

    def save_result(self, result, session_id):

        with self.get_connection() as connection:

            connection.execute("""
                INSERT INTO test_results (
                    session_id,
                    test_id,
                    test_name,
                    expected,
                    measured,
                    passed,
                    duration_ms,
                    message,
                    source,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id,
                result.test_id,
                result.name,
                str(result.expected),
                str(result.measured),
                int(result.passed),
                result.duration_ms,
                result.message,
                result.source,
                datetime.now().isoformat(
                    timespec="seconds"
                )
            ))

    def get_results(
        self,
        test_id=None,
        passed=None,
        source=None,
        session_id=None
    ):

        query = """
            SELECT *
            FROM test_results
            WHERE 1 = 1
        """

        parameters = []

        if test_id is not None:
            query += " AND test_id = ?"
            parameters.append(test_id)

        if passed is not None:
            query += " AND passed = ?"
            parameters.append(int(passed))

        if source is not None:
            query += " AND source = ?"
            parameters.append(source)

        if session_id is not None:
            query += " AND session_id = ?"
            parameters.append(session_id)

        query += " ORDER BY id DESC"

        with self.get_connection() as connection:

            rows = connection.execute(
                query,
                parameters
            ).fetchall()

            return [dict(row) for row in rows]

    def get_sessions(self, source):
        with self.get_connection() as connection:
            rows = connection.execute("""
                SELECT session_id, MIN(created_at) AS started_at,
                       COUNT(*) AS total, MAX(id) AS last_id
                FROM test_results WHERE source = ?
                GROUP BY session_id ORDER BY last_id DESC
            """, (source,)).fetchall()
            return [dict(row) for row in rows]

    def get_statistics(self):

        with self.get_connection() as connection:

            row = connection.execute("""
                SELECT
                    COUNT(*) AS total,
                    COALESCE(SUM(passed), 0) AS passed,
                    COALESCE(AVG(duration_ms), 0)
                        AS average_duration
                FROM test_results
            """).fetchone()

        total = row["total"]
        passed = row["passed"]
        failed = total - passed

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "success_rate": (
                passed / total * 100
                if total > 0 else 0
            ),
            "average_duration": row["average_duration"]
        }

    def clear_history(self):

        with self.get_connection() as connection:

            connection.execute(
                "DELETE FROM test_results"
            )
