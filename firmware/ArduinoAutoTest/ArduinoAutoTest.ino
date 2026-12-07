
#include "config.h"
#include "hardware_tests.h"
#include "protocol.h"


void setup() {

    HardwareTests::begin();

    SerialProtocol::begin();
}


void loop() {

    SerialProtocol::update();
}
