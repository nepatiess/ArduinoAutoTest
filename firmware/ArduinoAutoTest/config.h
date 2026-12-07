
#ifndef CONFIG_H
#define CONFIG_H

#include <Arduino.h>

namespace Config {

    constexpr unsigned long BAUD_RATE = 115200;

    constexpr uint8_t PROTOCOL_VERSION = 1;

    constexpr char DEVICE_NAME[] = "ArduinoAutoTest";

    // Digital input test
    constexpr uint8_t DIGITAL_INPUT_PIN = 2;
    constexpr uint8_t DIGITAL_INPUT_SIGNAL_PIN = 3;

    // Digital output test
    constexpr uint8_t DIGITAL_OUTPUT_PIN = 4;
    constexpr uint8_t DIGITAL_OUTPUT_READ_PIN = 5;

    // PWM test
    constexpr uint8_t PWM_OUTPUT_PIN = 9;
    constexpr uint8_t PWM_INPUT_PIN = 8;
    constexpr uint8_t PWM_VALUE = 128;

    constexpr float PWM_TOLERANCE = 2.0f;

    constexpr unsigned long PWM_TIMEOUT_US = 10000;

    constexpr uint8_t PWM_SAMPLE_COUNT = 5;

    // Analog input test
    constexpr uint8_t ANALOG_INPUT_PIN = A0;

    constexpr float ADC_REFERENCE = 5.0f;
    constexpr float ADC_MAX_VALUE = 1023.0f;

    constexpr float EXPECTED_VOLTAGE = 2.50f;
    constexpr float ANALOG_TOLERANCE = 0.05f;

    constexpr uint8_t ANALOG_SAMPLE_COUNT = 32;

    // I2C test
    constexpr uint8_t I2C_ADDRESS = 0x27;

    constexpr unsigned long I2C_TIMEOUT_US = 25000;

    // Serial protocol
    constexpr uint16_t SERIAL_BUFFER_SIZE = 192;

}

#endif
