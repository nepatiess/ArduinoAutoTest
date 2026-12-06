import random
import time

from app.core.models import TestResult


class ArduinoSimulator:

    def __init__(self, fault_rate=0.20):

        self.fault_rate = fault_rate

    def has_fault(self):

        return random.random() < self.fault_rate

    def test_digital_input(self):

        start = time.perf_counter()

        expected = "HIGH / LOW"

        measured = (
            "HIGH / HIGH"
            if self.has_fault()
            else expected
        )

        passed = measured == expected

        return TestResult(
            test_id="DIGITAL_INPUT",
            name="Dijital Giriş",
            expected=expected,
            measured=measured,
            passed=passed,
            duration_ms=self.elapsed_ms(start),
            message=(
                "Dijital giriş doğru çalışıyor."
                if passed
                else "Dijital giriş hatası algılandı."
            )
        )

    def test_digital_output(self):

        start = time.perf_counter()

        expected = "HIGH / LOW"

        measured = (
            "LOW / LOW"
            if self.has_fault()
            else expected
        )

        passed = measured == expected

        return TestResult(
            test_id="DIGITAL_OUTPUT",
            name="Dijital Çıkış",
            expected=expected,
            measured=measured,
            passed=passed,
            duration_ms=self.elapsed_ms(start),
            message=(
                "Dijital çıkış doğru çalışıyor."
                if passed
                else "Dijital çıkış hatası algılandı."
            )
        )

    def test_analog_input(self):

        start = time.perf_counter()

        expected = 2.50
        tolerance = 0.05

        if self.has_fault():
            measured = random.uniform(2.65, 3.10)
        else:
            measured = random.uniform(2.46, 2.54)

        measured = round(measured, 3)

        error = abs(expected - measured)

        passed = error <= tolerance

        return TestResult(
            test_id="ANALOG_INPUT",
            name="Analog Giriş",
            expected=f"{expected:.2f} V",
            measured=f"{measured:.3f} V",
            passed=passed,
            duration_ms=self.elapsed_ms(start),
            message=f"Mutlak ölçüm hatası: {error:.3f} V"
        )

    def test_pwm_output(self):

        start = time.perf_counter()

        expected = 128 / 255 * 100
        tolerance = 2.0

        if self.has_fault():
            measured = random.uniform(35, 44)
        else:
            measured = expected + random.uniform(-1, 1)

        measured = round(measured, 2)

        error = abs(expected - measured)

        passed = error <= tolerance

        return TestResult(
            test_id="PWM_OUTPUT",
            name="PWM Çıkışı",
            expected=f"%{expected:.2f}",
            measured=f"%{measured:.2f}",
            passed=passed,
            duration_ms=self.elapsed_ms(start),
            message=f"Görev döngüsü hatası: {error:.2f} yüzde puan"
        )

    def test_i2c(self):

        start = time.perf_counter()

        expected = "0x27"

        measured = (
            "Yanıt yok"
            if self.has_fault()
            else expected
        )

        passed = measured == expected

        return TestResult(
            test_id="I2C",
            name="I²C Haberleşmesi",
            expected=expected,
            measured=measured,
            passed=passed,
            duration_ms=self.elapsed_ms(start),
            message=(
                "I²C cihazı algılandı."
                if passed
                else "I²C cihazından yanıt alınamadı."
            )
        )

    def elapsed_ms(self, start):

        return round(
            (time.perf_counter() - start) * 1000,
            3
        )

    def run_all_tests(self):

        return [
            self.test_digital_input(),
            self.test_digital_output(),
            self.test_analog_input(),
            self.test_pwm_output(),
            self.test_i2c()
        ]