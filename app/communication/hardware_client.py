
import time
from threading import Lock

from app.communication.protocol import (
    Protocol,
    ProtocolError
)
from app.core.models import TestResult
from app.core.test_engine import TestEngine


class HardwareClient:

    def __init__(self, serial_client, timeout=5.0):

        self.serial_client = serial_client
        self.timeout = timeout
        self.request_id = 0
        self.verified = False
        self.lock = Lock()

    def next_request_id(self):

        self.request_id += 1

        return self.request_id

    def wait_for_response(self, request_id):

        deadline = time.monotonic() + self.timeout

        while time.monotonic() < deadline:

            messages = self.serial_client.read_messages()

            for message in messages:

                try:
                    data = Protocol.decode(message)

                except ProtocolError:
                    continue

                if data.get("id") != request_id:
                    continue

                return Protocol.validate_response(
                    data,
                    request_id
                )

            time.sleep(0.01)

        raise TimeoutError(
            "Arduino zamanında yanıt vermedi."
        )

    def ping(self):

        with self.lock:

            self.verified = False

            request_id = self.next_request_id()

            message = Protocol.create_ping(
                request_id
            )

            self.serial_client.send(message)

            response = self.wait_for_response(
                request_id
            )

            Protocol.validate_pong(
                response,
                request_id
            )

            self.verified = True

            return response

    def run_test(self, test_id):

        with self.lock:

            if not self.verified:
                raise ConnectionError(
                    "Önce Arduino bağlantısı "
                    "doğrulanmalıdır."
                )

            if not self.serial_client.is_connected:
                self.verified = False

                raise ConnectionError(
                    "Arduino bağlantısı kapalı."
                )

            request_id = self.next_request_id()

            message = Protocol.create_test_request(
                request_id,
                test_id
            )

            try:
                self.serial_client.send(message)

                response = self.wait_for_response(
                    request_id
                )

                data = Protocol.validate_test_result(
                    response,
                    request_id,
                    test_id
                )

            except Exception:
                self.verified = False
                raise

            return TestResult(
                test_id=test_id,
                name=TestEngine.TEST_NAMES[test_id],
                expected=data["expected"],
                measured=data["measured"],
                passed=data["passed"],
                duration_ms=float(data["duration_ms"]),
                message=data["message"],
                source="hardware"
            )

    def test_digital_input(self):
        return self.run_test("DIGITAL_INPUT")

    def test_digital_output(self):
        return self.run_test("DIGITAL_OUTPUT")

    def test_analog_input(self):
        return self.run_test("ANALOG_INPUT")

    def test_pwm_output(self):
        return self.run_test("PWM_OUTPUT")

    def test_i2c(self):
        return self.run_test("I2C")

    def run_all_tests(self):

        return [
            self.run_test(test_id)
            for test_id in Protocol.TEST_IDS
        ]
