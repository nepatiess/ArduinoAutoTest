
import pytest

from app.communication.protocol import (
    Protocol,
    ProtocolError
)


def test_create_ping():

    message = Protocol.create_ping(1)
    data = Protocol.decode(message)

    assert data["id"] == 1
    assert data["command"] == "PING"


def test_create_test_request():

    message = Protocol.create_test_request(
        2,
        "ANALOG_INPUT"
    )

    data = Protocol.decode(message)

    assert data["id"] == 2
    assert data["command"] == "RUN_TEST"
    assert data["test"] == "ANALOG_INPUT"


def test_invalid_json():

    with pytest.raises(ProtocolError):
        Protocol.decode("invalid json")


def test_invalid_message_type():

    with pytest.raises(ProtocolError):
        Protocol.decode("[1, 2, 3]")


def test_invalid_test_id():

    with pytest.raises(ProtocolError):
        Protocol.create_test_request(
            1,
            "UNKNOWN_TEST"
        )


def test_valid_pong():

    response = {
        "id": 1,
        "type": "PONG",
        "device": "ArduinoAutoTest",
        "version": 1
    }

    result = Protocol.validate_pong(
        response,
        1
    )

    assert result["type"] == "PONG"


def test_wrong_device():

    response = {
        "id": 1,
        "type": "PONG",
        "device": "Unknown",
        "version": 1
    }

    with pytest.raises(ProtocolError):
        Protocol.validate_pong(response, 1)


def test_wrong_request_id():

    response = {
        "id": 5,
        "type": "PONG"
    }

    with pytest.raises(ProtocolError):
        Protocol.validate_response(
            response,
            1
        )


def test_valid_test_result():

    response = {
        "id": 1,
        "type": "TEST_RESULT",
        "test": "ANALOG_INPUT",
        "expected": "2.50 V",
        "measured": "2.48 V",
        "passed": True,
        "duration_ms": 12.5,
        "message": "Test successful"
    }

    result = Protocol.validate_test_result(
        response,
        1,
        "ANALOG_INPUT"
    )

    assert result["passed"] is True


def test_missing_result_field():

    response = {
        "id": 1,
        "type": "TEST_RESULT",
        "test": "ANALOG_INPUT"
    }

    with pytest.raises(ProtocolError):
        Protocol.validate_test_result(
            response,
            1,
            "ANALOG_INPUT"
        )
