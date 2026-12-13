
import pytest

from app.communication.protocol import Protocol
from app.communication.hardware_client import HardwareClient


class FakeSerialClient:

    def __init__(self, respond=True):

        self.is_connected = True
        self.respond = respond
        self.messages = []

    def send(self, message):

        if not self.respond:
            return

        request = Protocol.decode(message)

        if request["command"] == "PING":

            response = {
                "id": request["id"],
                "type": "PONG",
                "device": "ArduinoAutoTest",
                "version": 1
            }

        elif request["command"] == "RUN_TEST":

            response = {
                "id": request["id"],
                "type": "TEST_RESULT",
                "test": request["test"],
                "expected": "2.50 V",
                "measured": "2.48 V",
                "passed": True,
                "duration_ms": 12.5,
                "message": "Test successful"
            }

        else:
            return

        self.messages.append(
            Protocol.encode(response)
        )

    def read_messages(self):

        messages = self.messages.copy()
        self.messages.clear()

        return messages


def test_hardware_ping():

    serial_client = FakeSerialClient()
    hardware = HardwareClient(serial_client)

    response = hardware.ping()

    assert response["type"] == "PONG"
    assert hardware.verified is True


def test_hardware_analog_input():

    serial_client = FakeSerialClient()
    hardware = HardwareClient(serial_client)

    hardware.ping()

    result = hardware.test_analog_input()

    assert result.passed is True
    assert result.test_id == "ANALOG_INPUT"
    assert result.measured == "2.48 V"
    assert result.source == "hardware"


def test_unverified_connection():

    serial_client = FakeSerialClient()
    hardware = HardwareClient(serial_client)

    with pytest.raises(ConnectionError):
        hardware.test_analog_input()


def test_response_timeout():

    serial_client = FakeSerialClient(
        respond=False
    )

    hardware = HardwareClient(
        serial_client,
        timeout=0.1
    )

    with pytest.raises(TimeoutError):
        hardware.ping()


def test_test_timeout_invalidates_connection():
    serial_client = FakeSerialClient()
    hardware = HardwareClient(serial_client, timeout=0.02)
    hardware.ping()
    serial_client.respond = False
    with pytest.raises(TimeoutError):
        hardware.test_analog_input()
    assert not hardware.verified
    with pytest.raises(ConnectionError):
        hardware.test_analog_input()
