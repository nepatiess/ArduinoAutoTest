
import math
import re

import pandas as pd


class PerformanceAnalyzer:

    @staticmethod
    def extract_number(value):

        text = str(value).strip().replace(",", ".")

        match = re.fullmatch(
            r"\s*%?\s*([-+]?\d+(?:\.\d+)?)\s*(?:V|%)?\s*",
            text
        )

        if match is None:
            return None

        number = float(match.group(1))

        return number if math.isfinite(number) else None

    @staticmethod
    def calculate_summary(results):

        if not results:

            return {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "success_rate": 0,
                "average_duration": 0,
                "min_duration": 0,
                "max_duration": 0
            }

        df = pd.DataFrame(results)

        total = len(df)
        passed = int(df["passed"].sum())

        return {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "success_rate": passed / total * 100,
            "average_duration": float(
                df["duration_ms"].mean()
            ),
            "min_duration": float(
                df["duration_ms"].min()
            ),
            "max_duration": float(
                df["duration_ms"].max()
            )
        }

    @staticmethod
    def calculate_by_test(results):

        if not results:
            return []

        df = pd.DataFrame(results)

        grouped = df.groupby(
            ["test_id", "test_name"]
        ).agg(
            total=("passed", "count"),
            passed=("passed", "sum"),
            average_duration=("duration_ms", "mean"),
            min_duration=("duration_ms", "min"),
            max_duration=("duration_ms", "max")
        ).reset_index()

        grouped["failed"] = (
            grouped["total"] - grouped["passed"]
        )

        grouped["success_rate"] = (
            grouped["passed"]
            / grouped["total"]
            * 100
        )

        return grouped.to_dict("records")

    @classmethod
    def calculate_measurements(cls, results, test_id):

        measurements = []

        ordered_results = sorted(
            results,
            key=lambda result: result.get("id", 0)
        )

        for result in ordered_results:

            if result["test_id"] != test_id:
                continue

            expected = cls.extract_number(
                result["expected"]
            )

            measured = cls.extract_number(
                result["measured"]
            )

            if expected is None or measured is None:
                continue

            measurements.append({
                "expected": expected,
                "measured": measured,
                "error": measured - expected,
                "absolute_error": abs(
                    measured - expected
                ),
                "passed": bool(result["passed"])
            })

        return measurements

    @classmethod
    def calculate_measurement_statistics(
        cls,
        results,
        test_id
    ):

        measurements = cls.calculate_measurements(
            results,
            test_id
        )

        if not measurements:

            return {
                "count": 0,
                "mean": None,
                "mean_absolute_error": None,
                "max_absolute_error": None,
                "standard_deviation": None
            }

        df = pd.DataFrame(measurements)

        return {
            "count": len(df),
            "mean": float(
                df["measured"].mean()
            ),
            "mean_absolute_error": float(
                df["absolute_error"].mean()
            ),
            "max_absolute_error": float(
                df["absolute_error"].max()
            ),
            "standard_deviation": (
                float(df["measured"].std(ddof=1))
                if len(df) > 1
                else None
            )
        }
