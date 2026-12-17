#include "tmp1075.h"

// ---------------------------------------------------------------
// Initialize I2C on default ESP32 pins (SDA=21, SCL=22)
// and confirm the sensor is present on the bus
// ---------------------------------------------------------------
bool tmp1075_init() {
    Wire.begin();  // SDA=21, SCL=22 by default on ESP32

    // Probe the I2C bus for the sensor address
    Wire.beginTransmission(TMP1075_ADDRESS);
    uint8_t error = Wire.endTransmission();

    if (error == 0) {
        Serial.print("TMP1075 found at I2C address 0x");
        Serial.println(TMP1075_ADDRESS, HEX);
        return true;
    } else {
        Serial.print("TMP1075 NOT found at 0x");
        Serial.print(TMP1075_ADDRESS, HEX);
        Serial.print(" - I2C error code: ");
        Serial.println(error);
        return false;
    }
}

// ---------------------------------------------------------------
// Read raw 16-bit temperature register value
//
// The TMP1075 temperature register is 16 bits:
//   Bits [15:4] = 12-bit temperature data (two's complement)
//   Bits [3:0]  = always 0 (unused)
//
// The sensor sends MSB first, then LSB (big-endian).
// Resolution: 0.0625 C per LSB (after shifting right by 4)
// ---------------------------------------------------------------
int16_t tmp1075_read_raw() {
    // Point to the temperature register
    Wire.beginTransmission(TMP1075_ADDRESS);
    Wire.write(TMP1075_REG_TEMP);
    Wire.endTransmission(false);  // false = repeated start (no STOP)

    // Request 2 bytes from the sensor
    Wire.requestFrom((uint8_t)TMP1075_ADDRESS, (uint8_t)2);

    if (Wire.available() < 2) {
        Serial.println("ERROR: Could not read 2 bytes from TMP1075");
        return 0;
    }

    uint8_t msb = Wire.read();
    uint8_t lsb = Wire.read();

    // Combine into a 16-bit signed integer (big-endian)
    int16_t raw = ((int16_t)msb << 8) | lsb;

    return raw;
}

// ---------------------------------------------------------------
// Convert raw register value to degrees Celsius
//   - The 12-bit value occupies bits [15:4]
//   - Shift right by 4 to get the 12-bit value
//   - Multiply by 0.0625 (1/16) to get degrees Celsius
// ---------------------------------------------------------------
float tmp1075_read_celsius() {
    int16_t raw = tmp1075_read_raw();
    // Arithmetic right shift preserves the sign bit for negative temps
    raw >>= 4;
    return raw * 0.0625f;
}

// ---------------------------------------------------------------
// Convert Celsius to Fahrenheit
// ---------------------------------------------------------------
float tmp1075_read_fahrenheit() {
    return tmp1075_read_celsius() * 9.0f / 5.0f + 32.0f;
}
