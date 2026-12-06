
import pytest

from app.database.database_manager import DatabaseManager
from app.core.models import TestResult


@pytest.fixture
def database(tmp_path):

    return DatabaseManager(
        tmp_path / "test_autotest.db"
    )


def create_result(passed=True, source="simulation"):

    return TestResult(
        test_id="ANALOG_INPUT",
        name="Analog Giriş",
        expected="2.50 V",
        measured="2.48 V" if passed else "1.20 V",
        passed=passed,
        duration_ms=12.5,
        message="Test sonucu",
        source=source
    )


def test_database_creation(database):

    assert database.db_path.exists()


def test_save_result(database):

    database.save_result(
        create_result(),
        "session-1"
    )

    results = database.get_results()

    assert len(results) == 1
    assert results[0]["test_id"] == "ANALOG_INPUT"
    assert results[0]["session_id"] == "session-1"


def test_filter_passed(database):

    database.save_result(
        create_result(True),
        "session-1"
    )

    database.save_result(
        create_result(False),
        "session-1"
    )

    results = database.get_results(passed=True)

    assert len(results) == 1
    assert results[0]["passed"] == 1


def test_filter_source(database):

    database.save_result(
        create_result(source="simulation"),
        "session-1"
    )

    database.save_result(
        create_result(source="hardware"),
        "session-2"
    )

    results = database.get_results(
        source="simulation"
    )

    assert len(results) == 1
    assert results[0]["source"] == "simulation"


def test_filter_test_id(database):

    database.save_result(
        create_result(),
        "session-1"
    )

    results = database.get_results(
        test_id="PWM_OUTPUT"
    )

    assert len(results) == 0


def test_statistics(database):

    database.save_result(
        create_result(True),
        "session-1"
    )

    database.save_result(
        create_result(False),
        "session-1"
    )

    stats = database.get_statistics()

    assert stats["total"] == 2
    assert stats["passed"] == 1
    assert stats["failed"] == 1
    assert stats["success_rate"] == 50


def test_clear_history(database):

    database.save_result(
        create_result(),
        "session-1"
    )

    database.clear_history()

    assert len(database.get_results()) == 0


def test_data_persistence(database):

    database.save_result(
        create_result(),
        "session-1"
    )

    reopened_database = DatabaseManager(
        database.db_path
    )

    assert len(
        reopened_database.get_results()
    ) == 1
