
#ifndef PROTOCOL_H
#define PROTOCOL_H

#include <Arduino.h>

#include "config.h"
#include "hardware_tests.h"


class SerialProtocol {

public:

    static void begin();

    static void update();

private:

    static char buffer[
        Config::SERIAL_BUFFER_SIZE
    ];

    static uint16_t bufferIndex;

    static bool overflow;

    static void processMessage(
        char* message
    );

    static void sendPong(
        unsigned long requestId
    );

    static void sendTestResult(
        unsigned long requestId,
        const HardwareTestResult& result
    );

    static void sendError(
        unsigned long requestId,
        const char* message
    );

};

#endif
