
class TestEngine:

    TEST_NAMES = {
        "DIGITAL_INPUT": "Dijital Giriş",
        "DIGITAL_OUTPUT": "Dijital Çıkış",
        "ANALOG_INPUT": "Analog Giriş",
        "PWM_OUTPUT": "PWM Çıkışı",
        "I2C": "I²C Haberleşmesi"
    }

    def __init__(self, device):

        self.device = device

        self.test_methods = {
            "DIGITAL_INPUT": device.test_digital_input,
            "DIGITAL_OUTPUT": device.test_digital_output,
            "ANALOG_INPUT": device.test_analog_input,
            "PWM_OUTPUT": device.test_pwm_output,
            "I2C": device.test_i2c
        }

    def run_test(self, test_id):

        if test_id not in self.test_methods:
            raise ValueError(
                f"Geçersiz test kodu: {test_id}"
            )

        return self.test_methods[test_id]()

    def run_tests(
        self,
        selected_tests,
        repeat_count=1,
        on_result=None,
        should_stop=None
    ):

        if repeat_count < 1:
            raise ValueError(
                "Tekrar sayısı en az 1 olmalıdır."
            )

        results = []
        total = len(selected_tests) * repeat_count

        for repeat in range(repeat_count):

            for test_id in selected_tests:

                if should_stop and should_stop():
                    return results

                result = self.run_test(test_id)

                results.append(result)

                if on_result:
                    on_result(
                        result,
                        len(results),
                        total,
                        repeat + 1
                    )

        return results

    @staticmethod
    def calculate_statistics(results):

        total = len(results)

        passed = sum(
            1 for result in results
            if result.passed
        )

        failed = total - passed

        success_rate = (
            passed / total * 100
            if total > 0
            else 0
        )

        average_duration = (
            sum(r.duration_ms for r in results) / total
            if total > 0
            else 0
        )

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "success_rate": success_rate,
            "average_duration": average_duration
        }
