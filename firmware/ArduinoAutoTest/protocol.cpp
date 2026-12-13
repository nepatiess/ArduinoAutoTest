
#include "protocol.h"
#include "status_lcd.h"

#include <ArduinoJson.h>
#include <string.h>
#include <math.h>


char SerialProtocol::buffer[
    Config::SERIAL_BUFFER_SIZE
];

uint16_t SerialProtocol::bufferIndex = 0;

bool SerialProtocol::overflow = false;


// Metinleri JSON formatina uygun yazdirir.
static void printJsonString(const char* value) {

    Serial.print('"');

    if (value != nullptr) {

        while (*value) {

            unsigned char character = *value++;

            switch (character) {

                case '"':
                    Serial.print(F("\\\""));
                    break;

                case '\\':
                    Serial.print(F("\\\\"));
                    break;

                case '\n':
                    Serial.print(F("\\n"));
                    break;

                case '\r':
                    Serial.print(F("\\r"));
                    break;

                case '\t':
                    Serial.print(F("\\t"));
                    break;

                default:

                    if (character < 32) {

                        Serial.print(F("\\u00"));

                        if (character < 16) {
                            Serial.print('0');
                        }

                        Serial.print(character, HEX);

                    } else {

                        Serial.write(character);
                    }

                    break;
            }
        }
    }

    Serial.print('"');
}


// Seri haberlesmeyi baslatir.
void SerialProtocol::begin() {

    Serial.begin(Config::BAUD_RATE);

    bufferIndex = 0;
    overflow = false;
}


// Gelen seri mesajlari okur.
void SerialProtocol::update() {

    while (Serial.available() > 0) {

        char character = Serial.read();

        if (character == '\r') {
            continue;
        }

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


// Gelen JSON komutunu isler.
void SerialProtocol::processMessage(
    char* message
) {

    unsigned long requestId = 0;

    TestType testType = TestType::UNKNOWN;

    // JSON nesnesi donanim testi oncesinde
    // bellekten temizlenir.
    {

        StaticJsonDocument<192> document;

        DeserializationError error =
            deserializeJson(
                document,
                message
            );

        if (error || !document.is<JsonObject>()) {

            sendError(
                0,
                error ? error.c_str() : "JSON object required"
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

        requestId =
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

        if (strcmp(command, "PING") == 0) {

            sendPong(requestId);

            return;
        }

        if (strcmp(command, "RUN_TEST") != 0) {

            sendError(
                requestId,
                "Unknown command"
            );

            return;
        }

        const char* testId =
            document["test"] | "";

        testType =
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
    }

    HardwareTestResult result =
        HardwareTests::run(testType);

    sendTestResult(
        requestId,
        result
    );
    StatusLcd::finished(result);
}


// Arduino kimlik dogrulama yaniti.
void SerialProtocol::sendPong(
    unsigned long requestId
) {

    Serial.print(F("{\"id\":"));

    Serial.print(requestId);

    Serial.print(F(",\"type\":\"PONG\""));

    Serial.print(F(",\"device\":"));

    printJsonString(Config::DEVICE_NAME);

    Serial.print(F(",\"version\":"));

    Serial.print(Config::PROTOCOL_VERSION);

    Serial.println('}');
}


// Donanim testi sonucunu gonderir.
void SerialProtocol::sendTestResult(
    unsigned long requestId,
    const HardwareTestResult& result
) {

    if (
        !isfinite(result.durationMs) ||
        result.durationMs < 0
    ) {

        sendError(
            requestId,
            "Invalid test duration"
        );

        return;
    }

    Serial.print(F("{\"id\":"));

    Serial.print(requestId);

    Serial.print(F(",\"type\":\"TEST_RESULT\""));

    Serial.print(F(",\"test\":"));

    printJsonString(result.testId);

    Serial.print(F(",\"expected\":"));

    printJsonString(result.expected);

    Serial.print(F(",\"measured\":"));

    printJsonString(result.measured);

    Serial.print(F(",\"passed\":"));

    if (result.passed) {

        Serial.print(F("true"));

    } else {

        Serial.print(F("false"));
    }

    Serial.print(F(",\"duration_ms\":"));

    Serial.print(result.durationMs, 3);

    Serial.print(F(",\"message\":"));

    printJsonString(result.message);

    Serial.println('}');
}


// Hata mesajini gonderir.
void SerialProtocol::sendError(
    unsigned long requestId,
    const char* message
) {

    Serial.print(F("{\"id\":"));

    Serial.print(requestId);

    Serial.print(F(",\"type\":\"ERROR\""));

    Serial.print(F(",\"message\":"));

    printJsonString(message);

    Serial.println('}');
}
