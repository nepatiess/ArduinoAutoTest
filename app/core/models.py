from dataclasses import dataclass


@dataclass
class TestResult:

    test_id: str
    name: str
    expected: str
    measured: str
    passed: bool
    duration_ms: float
    message: str
    source: str = "simulation"