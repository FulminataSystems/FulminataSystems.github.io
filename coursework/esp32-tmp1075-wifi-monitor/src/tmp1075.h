#ifndef TMP1075_H
#define TMP1075_H

#include <Arduino.h>
#include <Wire.h>

// ---------------------------------------------------------------
// TMP1075 I2C Address
// Set by pins A2, A1, A0 on the sensor. With all tied to GND: 0x48
//   A2=0, A1=0, A0=0 -> 0x48  (default)
//   A2=0, A1=0, A0=1 -> 0x49
//   A2=0, A1=1, A0=0 -> 0x4A
//   A2=0, A1=1, A0=1 -> 0x4B
//   A2=1, A1=0, A0=0 -> 0x4C
//   A2=1, A1=0, A0=1 -> 0x4D
//   A2=1, A1=1, A0=0 -> 0x4E
//   A2=1, A1=1, A0=1 -> 0x4F
// ---------------------------------------------------------------
#define TMP1075_ADDRESS   0x48

// TMP1075 register pointers
#define TMP1075_REG_TEMP  0x00   // Temperature register (read-only)
#define TMP1075_REG_CFGR  0x01   // Configuration register
#define TMP1075_REG_LLIM  0x02   // Low limit register
#define TMP1075_REG_HLIM  0x03   // High limit register

/**
 * Initializes I2C and verifies the TMP1075 is reachable.
 * Returns true on success, false if sensor not found.
 */
bool tmp1075_init();

/**
 * Reads the raw 16-bit value from the temperature register.
 * Returns the raw register value (big-endian, top 12 bits are data).
 */
int16_t tmp1075_read_raw();

/**
 * Returns the temperature in degrees Celsius.
 */
float tmp1075_read_celsius();

/**
 * Returns the temperature in degrees Fahrenheit.
 */
float tmp1075_read_fahrenheit();

#endif // TMP1075_H
