
#ifndef HARDWARE_TESTS_H
#define HARDWARE_TESTS_H

#include <Arduino.h>

enum class TestType : uint8_t {

    DIGITAL_INPUT,
    DIGITAL_OUTPUT,
    ANALOG_INPUT,
    PWM_OUTPUT,
    I2C,
    UNKNOWN

};

struct HardwareTestResult {

    const char* testId;

    char expected[24];
    char measured[24];

    bool passed;

    float durationMs;

    const char* message;

};

class HardwareTests {

public:

    static void begin();

    static TestType parseTestType(
        const char* testId
    );

    static HardwareTestResult run(
        TestType testType
    );

private:

    static HardwareTestResult testDigitalInput();

    static HardwareTestResult testDigitalOutput();

    static HardwareTestResult testAnalogInput();

    static HardwareTestResult testPwmOutput();

    static HardwareTestResult testI2C();

    static HardwareTestResult testDigitalLoopback(
        uint8_t outputPin,
        uint8_t inputPin,
        const char* testId
    );

};

#endif
