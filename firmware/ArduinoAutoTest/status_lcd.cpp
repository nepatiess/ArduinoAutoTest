#include "status_lcd.h"
#include "config.h"
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

namespace {

    LiquidCrystal_I2C lcd(Config::I2C_ADDRESS, 16, 2);

    bool ready = false;

    bool available() {
        if (!ready) {
            return false;
        }

        Wire.beginTransmission(Config::I2C_ADDRESS);

        return Wire.endTransmission() == 0;
    }

    void line(uint8_t row, const char* text) {

        lcd.setCursor(0, row);

        bool ended = false;

        for (uint8_t i = 0; i < 16; ++i) {

            if (!ended && *text == '\0') {
                ended = true;
            }

            lcd.write(
                static_cast<uint8_t>(
                    ended ? ' ' : *text++
                )
            );
        }
    }
}

void StatusLcd::begin() {

    ready = false;

    Wire.begin();

    delay(100);

    Wire.beginTransmission(Config::I2C_ADDRESS);

    if (Wire.endTransmission() != 0) {
        return;
    }

    lcd.begin(16, 2);
    lcd.backlight();
    lcd.clear();

    lcd.setCursor(0, 0);
    lcd.print(F("AUTOTEST STUDIO"));

    lcd.setCursor(0, 1);
    lcd.print(F("SYSTEM READY"));

    ready = true;
}

void StatusLcd::finished(
    const HardwareTestResult& result
) {

    if (!available()) {
        return;
    }

    char title[17];
    snprintf(title, sizeof(title), "%.16s", result.testId);
    for (char* c = title; *c; ++c) {
        if (*c == '_') *c = ' ';
    }
    line(0, title);

    char text[17];

    snprintf(
        text,
        sizeof(text),
        "%s: %.10s",
        result.passed ? "PASS" : "FAIL",
        result.measured
    );

    line(1, text);
}