#ifndef STATUS_LCD_H
#define STATUS_LCD_H

#include "hardware_tests.h"

namespace StatusLcd {

    void begin();

    void finished(
        const HardwareTestResult& result
    );
}

#endif