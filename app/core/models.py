
from dataclasses import dataclass


@dataclass
class TestResult:

    __test__ = False

    test_id: str
    name: str
    expected: str
    measured: str
    passed: bool
    duration_ms: float
    message: str
    source: str = "simulation"
