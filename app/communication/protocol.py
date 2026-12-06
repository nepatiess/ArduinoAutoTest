
import json
import math


class ProtocolError(Exception):
    pass


class Protocol:

    VERSION = 1

    TEST_IDS = (
        "DIGITAL_INPUT",
        "DIGITAL_OUTPUT",
        "ANALOG_INPUT",
        "PWM_OUTPUT",
        "I2C"
    )

    @staticmethod
    def encode(data):

        return json.dumps(
            data,
            ensure_ascii=True,
            separators=(",", ":"),
            allow_nan=False
        )

    @staticmethod
    def decode(message):

        try:
            data = json.loads(message)

        except json.JSONDecodeError as error:
            raise ProtocolError(
                "Geçersiz JSON mesajı."
            ) from error

        if not isinstance(data, dict):
            raise ProtocolError(
                "Mesaj bir JSON nesnesi olmalıdır."
            )

        return data

    @classmethod
    def create_ping(cls, request_id):

        return cls.encode({
            "id": request_id,
            "command": "PING"
        })

    @classmethod
    def create_test_request(cls, request_id, test_id):

        if test_id not in cls.TEST_IDS:
            raise ProtocolError(
                f"Geçersiz test kodu: {test_id}"
            )

        return cls.encode({
            "id": request_id,
            "command": "RUN_TEST",
            "test": test_id
        })

    @staticmethod
    def validate_response(data, request_id):

        if type(data.get("id")) is not int:
            raise ProtocolError(
                "Geçersiz mesaj kimliği."
            )

        if data["id"] != request_id:
            raise ProtocolError(
                "Mesaj kimliği eşleşmiyor."
            )

        if data.get("type") == "ERROR":
            raise ProtocolError(
                str(data.get(
                    "message",
                    "Arduino komut hatası."
                ))
            )

        return data

    @classmethod
    def validate_pong(cls, data, request_id):

        cls.validate_response(data, request_id)

        if data.get("type") != "PONG":
            raise ProtocolError(
                "PONG yanıtı bekleniyordu."
            )

        if data.get("device") != "ArduinoAutoTest":
            raise ProtocolError(
                "Uyumlu Arduino firmware bulunamadı."
            )

        if data.get("version") != cls.VERSION:
            raise ProtocolError(
                "Protokol sürümü uyumsuz."
            )

        return data

    @classmethod
    def validate_test_result(
        cls, data, request_id, test_id
    ):

        cls.validate_response(data, request_id)

        if data.get("type") != "TEST_RESULT":
            raise ProtocolError(
                "Geçersiz yanıt türü."
            )

        if data.get("test") != test_id:
            raise ProtocolError(
                "Test kodu eşleşmiyor."
            )

        required_fields = [
            "expected",
            "measured",
            "passed",
            "duration_ms",
            "message"
        ]

        for field in required_fields:
            if field not in data:
                raise ProtocolError(
                    f"Eksik sonuç alanı: {field}"
                )

        if type(data["passed"]) is not bool:
            raise ProtocolError(
                "Geçersiz başarı durumu."
            )

        duration = data["duration_ms"]

        if (
            type(duration) not in (int, float)
            or not math.isfinite(duration)
            or duration < 0
        ):
            raise ProtocolError(
                "Geçersiz test süresi."
            )

        for field in ("expected", "measured", "message"):
            if not isinstance(data[field], str):
                raise ProtocolError(
                    f"Geçersiz alan türü: {field}"
                )

        return data
