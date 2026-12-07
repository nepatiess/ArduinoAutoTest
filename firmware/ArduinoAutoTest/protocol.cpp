
#include "protocol.h"

#include <ArduinoJson.h>
#include <string.h>


char SerialProtocol::buffer[
    Config::SERIAL_BUFFER_SIZE
];

uint16_t SerialProtocol::bufferIndex = 0;

bool SerialProtocol::overflow = false;


void SerialProtocol::begin() {

    Serial.begin(Config::BAUD_RATE);

    bufferIndex = 0;
    overflow = false;
}


void SerialProtocol::update() {

    while (Serial.available() > 0) {

        char character = Serial.read();

        // Ignore carriage return
        if (character == '\r') {
            continue;
        }

        // End of JSON message
        if (character == '\n') {

            if (overflow) {

                sendError(
                    0,
                    "Message too long"
                );

            } else if (bufferIndex > 0) {

                buffer[bufferIndex] = '\0';

                processMessage(buffer);
            }

            bufferIndex = 0;
            overflow = false;

            continue;
        }

        if (overflow) {
            continue;
        }

        if (
            bufferIndex <
            Config::SERIAL_BUFFER_SIZE - 1
        ) {

            buffer[bufferIndex++] = character;

        } else {

            overflow = true;
        }
    }
}


void SerialProtocol::processMessage(
    char* message
) {

    StaticJsonDocument<192> document;

    DeserializationError error =
        deserializeJson(
            document,
            message
        );

    if (error || !document.is<JsonObject>()) {

        sendError(
            0,
            "Invalid JSON message"
        );

        return;
    }

    if (!document["id"].is<unsigned long>()) {

        sendError(
            0,
            "Invalid request ID"
        );

        return;
    }

    unsigned long requestId =
        document["id"].as<unsigned long>();

    if (requestId == 0) {

        sendError(
            0,
            "Invalid request ID"
        );

        return;
    }

    const char* command =
        document["command"] | "";

    // Device verification
    if (strcmp(command, "PING") == 0) {

        sendPong(requestId);

        return;
    }

    // Hardware test request
    if (strcmp(command, "RUN_TEST") == 0) {

        const char* testId =
            document["test"] | "";

        TestType testType =
            HardwareTests::parseTestType(
                testId
            );

        if (testType == TestType::UNKNOWN) {

            sendError(
                requestId,
                "Unknown test ID"
            );

            return;
        }

        HardwareTestResult result =
            HardwareTests::run(testType);

        sendTestResult(
            requestId,
            result
        );

        return;
    }

    sendError(
        requestId,
        "Unknown command"
    );
}


void SerialProtocol::sendPong(
    unsigned long requestId
) {

    StaticJsonDocument<128> document;

    document["id"] = requestId;

    document["type"] = "PONG";

    document["device"] =
        Config::DEVICE_NAME;

    document["version"] =
        Config::PROTOCOL_VERSION;

    serializeJson(
        document,
        Serial
    );

    Serial.println();
}


void SerialProtocol::sendTestResult(
    unsigned long requestId,
    const HardwareTestResult& result
) {

    StaticJsonDocument<256> document;

    document["id"] = requestId;

    document["type"] = "TEST_RESULT";

    document["test"] = result.testId;

    document["expected"] = result.expected;

    document["measured"] = result.measured;

    document["passed"] = result.passed;

    document["duration_ms"] =
        result.durationMs;

    document["message"] =
        result.message;

    if (document.overflowed()) {

        sendError(
            requestId,
            "Response buffer overflow"
        );

        return;
    }

    serializeJson(
        document,
        Serial
    );

    Serial.println();
}


void SerialProtocol::sendError(
    unsigned long requestId,
    const char* message
) {

    StaticJsonDocument<128> document;

    document["id"] = requestId;

    document["type"] = "ERROR";

    document["message"] = message;

    serializeJson(
        document,
        Serial
    );

    Serial.println();
}
