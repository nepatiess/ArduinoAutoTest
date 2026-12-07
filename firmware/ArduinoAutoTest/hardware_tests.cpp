
#include "hardware_tests.h"
#include "config.h"

#include <Wire.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>


void HardwareTests::begin() {

    pinMode(Config::DIGITAL_INPUT_PIN, INPUT_PULLUP);
    pinMode(Config::DIGITAL_INPUT_SIGNAL_PIN, OUTPUT);

    pinMode(Config::DIGITAL_OUTPUT_PIN, OUTPUT);
    pinMode(Config::DIGITAL_OUTPUT_READ_PIN, INPUT_PULLUP);

    pinMode(Config::PWM_OUTPUT_PIN, OUTPUT);
    pinMode(Config::PWM_INPUT_PIN, INPUT_PULLUP);

    pinMode(Config::ANALOG_INPUT_PIN, INPUT);

    digitalWrite(Config::DIGITAL_INPUT_SIGNAL_PIN, LOW);
    digitalWrite(Config::DIGITAL_OUTPUT_PIN, LOW);
    digitalWrite(Config::PWM_OUTPUT_PIN, LOW);

    analogReference(DEFAULT);

    Wire.begin();

    Wire.setWireTimeout(
        Config::I2C_TIMEOUT_US,
        true
    );
}


TestType HardwareTests::parseTestType(
    const char* testId
) {

    if (strcmp(testId, "DIGITAL_INPUT") == 0)
        return TestType::DIGITAL_INPUT;

    if (strcmp(testId, "DIGITAL_OUTPUT") == 0)
        return TestType::DIGITAL_OUTPUT;

    if (strcmp(testId, "ANALOG_INPUT") == 0)
        return TestType::ANALOG_INPUT;

    if (strcmp(testId, "PWM_OUTPUT") == 0)
        return TestType::PWM_OUTPUT;

    if (strcmp(testId, "I2C") == 0)
        return TestType::I2C;

    return TestType::UNKNOWN;
}


HardwareTestResult HardwareTests::run(
    TestType testType
) {

    unsigned long startTime = micros();

    HardwareTestResult result = {};

    switch (testType) {

        case TestType::DIGITAL_INPUT:
            result = testDigitalInput();
            break;

        case TestType::DIGITAL_OUTPUT:
            result = testDigitalOutput();
            break;

        case TestType::ANALOG_INPUT:
            result = testAnalogInput();
            break;

        case TestType::PWM_OUTPUT:
            result = testPwmOutput();
            break;

        case TestType::I2C:
            result = testI2C();
            break;

        default:

            result.testId = "UNKNOWN";

            strcpy(result.expected, "-");
            strcpy(result.measured, "-");

            result.passed = false;
            result.message = "Unknown test";

            break;
    }

    result.durationMs =
        (micros() - startTime) / 1000.0f;

    return result;
}


HardwareTestResult HardwareTests::testDigitalLoopback(
    uint8_t outputPin,
    uint8_t inputPin,
    const char* testId
) {

    HardwareTestResult result = {};

    result.testId = testId;

    strcpy(result.expected, "HIGH / LOW");

    // HIGH signal verification
    digitalWrite(outputPin, HIGH);

    delayMicroseconds(100);

    int highValue = digitalRead(inputPin);

    // LOW signal verification
    digitalWrite(outputPin, LOW);

    delayMicroseconds(100);

    int lowValue = digitalRead(inputPin);

    snprintf(
        result.measured,
        sizeof(result.measured),
        "%s / %s",
        highValue == HIGH ? "HIGH" : "LOW",
        lowValue == HIGH ? "HIGH" : "LOW"
    );

    result.passed =
        highValue == HIGH &&
        lowValue == LOW;

    result.message = result.passed
        ? "Digital loopback successful"
        : "Digital signal mismatch";

    return result;
}


HardwareTestResult HardwareTests::testDigitalInput() {

    return testDigitalLoopback(
        Config::DIGITAL_INPUT_SIGNAL_PIN,
        Config::DIGITAL_INPUT_PIN,
        "DIGITAL_INPUT"
    );
}


HardwareTestResult HardwareTests::testDigitalOutput() {

    return testDigitalLoopback(
        Config::DIGITAL_OUTPUT_PIN,
        Config::DIGITAL_OUTPUT_READ_PIN,
        "DIGITAL_OUTPUT"
    );
}


HardwareTestResult HardwareTests::testAnalogInput() {

    HardwareTestResult result = {};

    result.testId = "ANALOG_INPUT";

    unsigned long total = 0;

    // Discard the first ADC reading
    analogRead(Config::ANALOG_INPUT_PIN);

    // Collect multiple ADC samples
    for (
        uint8_t i = 0;
        i < Config::ANALOG_SAMPLE_COUNT;
        i++
    ) {

        total += analogRead(
            Config::ANALOG_INPUT_PIN
        );
    }

    float average =
        (float)total /
        Config::ANALOG_SAMPLE_COUNT;

    float voltage =
        average *
        Config::ADC_REFERENCE /
        Config::ADC_MAX_VALUE;

    float error = fabs(
        voltage - Config::EXPECTED_VOLTAGE
    );

    dtostrf(
        Config::EXPECTED_VOLTAGE,
        1,
        3,
        result.expected
    );

    strcat(result.expected, " V");

    dtostrf(
        voltage,
        1,
        3,
        result.measured
    );

    strcat(result.measured, " V");

    result.passed =
        error <= Config::ANALOG_TOLERANCE;

    result.message = result.passed
        ? "Analog measurement within tolerance"
        : "Analog measurement outside tolerance";

    return result;
}


HardwareTestResult HardwareTests::testPwmOutput() {

    HardwareTestResult result = {};

    result.testId = "PWM_OUTPUT";

    float expectedDuty =
        Config::PWM_VALUE / 255.0f * 100.0f;

    dtostrf(
        expectedDuty,
        1,
        2,
        result.expected
    );

    strcat(result.expected, "%");

    analogWrite(
        Config::PWM_OUTPUT_PIN,
        Config::PWM_VALUE
    );

    float totalDuty = 0.0f;

    for (
        uint8_t i = 0;
        i < Config::PWM_SAMPLE_COUNT;
        i++
    ) {

        unsigned long highTime = pulseIn(
            Config::PWM_INPUT_PIN,
            HIGH,
            Config::PWM_TIMEOUT_US
        );

        unsigned long lowTime = pulseIn(
            Config::PWM_INPUT_PIN,
            LOW,
            Config::PWM_TIMEOUT_US
        );

        if (highTime == 0 || lowTime == 0) {

            analogWrite(
                Config::PWM_OUTPUT_PIN,
                0
            );

            strcpy(result.measured, "No signal");

            result.passed = false;
            result.message = "PWM signal timeout";

            return result;
        }

        float period =
            (float)highTime + lowTime;

        float dutyCycle =
            highTime / period * 100.0f;

        totalDuty += dutyCycle;
    }

    analogWrite(
        Config::PWM_OUTPUT_PIN,
        0
    );

    float averageDuty =
        totalDuty /
        Config::PWM_SAMPLE_COUNT;

    float error = fabs(
        averageDuty - expectedDuty
    );

    dtostrf(
        averageDuty,
        1,
        2,
        result.measured
    );

    strcat(result.measured, "%");

    result.passed =
        error <= Config::PWM_TOLERANCE;

    result.message = result.passed
        ? "PWM measurement within tolerance"
        : "PWM measurement outside tolerance";

    return result;
}


HardwareTestResult HardwareTests::testI2C() {

    HardwareTestResult result = {};

    result.testId = "I2C";

    snprintf(
        result.expected,
        sizeof(result.expected),
        "0x%02X",
        Config::I2C_ADDRESS
    );

    Wire.clearWireTimeoutFlag();

    Wire.beginTransmission(
        Config::I2C_ADDRESS
    );

    uint8_t status = Wire.endTransmission();

    if (Wire.getWireTimeoutFlag()) {

        strcpy(result.measured, "Timeout");

        result.passed = false;
        result.message = "I2C communication timeout";

        Wire.clearWireTimeoutFlag();

        return result;
    }

    result.passed = status == 0;

    if (result.passed) {

        strcpy(
            result.measured,
            result.expected
        );

        result.message = "I2C device acknowledged";

    } else {

        snprintf(
            result.measured,
            sizeof(result.measured),
            "Error %u",
            (unsigned int)status
        );

        result.message = "I2C device did not acknowledge";
    }

    return result;
}
