
import pytest

from app.analysis.performance_analyzer import (
    PerformanceAnalyzer
)


@pytest.fixture
def analyzer():

    return PerformanceAnalyzer()


@pytest.fixture
def results():

    return [
        {
            "id": 1,
            "test_id": "ANALOG_INPUT",
            "test_name": "Analog Giriş",
            "expected": "2.50 V",
            "measured": "2.48 V",
            "passed": 1,
            "duration_ms": 10.0
        },
        {
            "id": 2,
            "test_id": "ANALOG_INPUT",
            "test_name": "Analog Giriş",
            "expected": "2.50 V",
            "measured": "2.60 V",
            "passed": 0,
            "duration_ms": 20.0
        },
        {
            "id": 3,
            "test_id": "PWM_OUTPUT",
            "test_name": "PWM Çıkışı",
            "expected": "50.20%",
            "measured": "49.80%",
            "passed": 1,
            "duration_ms": 30.0
        }
    ]


def test_extract_voltage(analyzer):

    assert analyzer.extract_number(
        "2.50 V"
    ) == 2.50


def test_extract_percentage(analyzer):

    assert analyzer.extract_number(
        "%50.20"
    ) == 50.20


def test_extract_invalid_value(analyzer):

    assert analyzer.extract_number(
        "Yanıt yok"
    ) is None


def test_empty_summary(analyzer):

    summary = analyzer.calculate_summary([])

    assert summary["total"] == 0
    assert summary["success_rate"] == 0


def test_summary(analyzer, results):

    summary = analyzer.calculate_summary(
        results
    )

    assert summary["total"] == 3
    assert summary["passed"] == 2
    assert summary["failed"] == 1

    assert summary["success_rate"] == pytest.approx(
        66.6667,
        rel=0.001
    )


def test_duration_statistics(analyzer, results):

    summary = analyzer.calculate_summary(
        results
    )

    assert summary["average_duration"] == 20.0
    assert summary["min_duration"] == 10.0
    assert summary["max_duration"] == 30.0


def test_group_by_test(analyzer, results):

    grouped = analyzer.calculate_by_test(
        results
    )

    analog = next(
        item for item in grouped
        if item["test_id"] == "ANALOG_INPUT"
    )

    assert analog["total"] == 2
    assert analog["passed"] == 1
    assert analog["success_rate"] == 50.0


def test_analog_mean_absolute_error(
    analyzer,
    results
):

    stats = analyzer.calculate_measurement_statistics(
        results,
        "ANALOG_INPUT"
    )

    assert stats["count"] == 2

    assert stats["mean_absolute_error"] == pytest.approx(
        0.06
    )


def test_pwm_mean_absolute_error(
    analyzer,
    results
):

    stats = analyzer.calculate_measurement_statistics(
        results,
        "PWM_OUTPUT"
    )

    assert stats["mean_absolute_error"] == pytest.approx(
        0.4
    )


def test_standard_deviation(
    analyzer,
    results
):

    stats = analyzer.calculate_measurement_statistics(
        results,
        "ANALOG_INPUT"
    )

    assert stats["standard_deviation"] == pytest.approx(
        0.0848528
    )


def test_single_measurement(
    analyzer,
    results
):

    stats = analyzer.calculate_measurement_statistics(
        results,
        "PWM_OUTPUT"
    )

    assert stats["standard_deviation"] is None


def test_empty_measurements(analyzer):

    stats = analyzer.calculate_measurement_statistics(
        [],
        "ANALOG_INPUT"
    )

    assert stats["count"] == 0
    assert stats["mean_absolute_error"] is None
