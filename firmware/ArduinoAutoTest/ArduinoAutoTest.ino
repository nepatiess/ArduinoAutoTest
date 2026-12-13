#include "config.h"
#include "hardware_tests.h"
#include "protocol.h"
#include "status_lcd.h"

void setup() {

    HardwareTests::begin();

    StatusLcd::begin();

    SerialProtocol::begin();
}

void loop() {

    SerialProtocol::update();
}