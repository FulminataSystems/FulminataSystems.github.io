# ESP32 TMP1075 WiFi Temperature Monitor

An ESP32 reads a TI TMP1075 temperature sensor over I2C and serves the readings three ways: the serial monitor, a web page, and a Telnet stream.

## Features

- **I2C driver for the TMP1075:** probes the bus, reads the 16-bit temperature register, and converts the 12-bit two's-complement value to °C (0.0625 °C per LSB) and °F
- **WiFi startup with retries:** `wifi_startup()` connects with a set number of attempts and prints either readable `WL_` status messages or raw codes
- **HTTP server (port 80):**
  - `/` is a page that refreshes every 5 seconds
  - `/data` returns plain text (`celsius=...&fahrenheit=...`) for scripts or phone apps
- **Telnet server (port 23):** streams a reading every 2 seconds to one connected client
- **HTTP client demo:** sends a raw GET request to Google and prints the response to serial

## Project layout

```
platformio.ini
src/
  main.cpp            WiFi, HTTP server, Telnet server, main loop
  wifi_startup.h/.cpp WiFi connection with retries and status strings
  tmp1075.h/.cpp      TMP1075 I2C driver
```

## Wiring

| TMP1075 | ESP32 |
|---|---|
| SDA | GPIO 21 |
| SCL | GPIO 22 |
| VCC | 3.3 V |
| GND | GND |
| A0, A1, A2 | GND (address 0x48) |

If you wire the address pins differently, change `TMP1075_ADDRESS` in `tmp1075.h`.

## Setup

1. Put your WiFi name and password in `src/main.cpp` (`ssid`, `pass`). Don't commit real credentials.
2. Build and upload with PlatformIO.
3. Open the serial monitor at 115200 baud to get the IP address.
4. Open `http://<ip>/` in a browser, or run `telnet <ip> 23`.

## Possible next step

The TMP1075 has an ALERT pin with programmable high and low limits (registers 0x02 and 0x03). Wiring it to a GPIO interrupt would give over-temperature alerts without polling.

## Skills shown

- I²C driver written from the datasheet: bus probe, register pointer write, repeated start, two's-complement conversion
- Wi-Fi station setup with retries and readable status codes
- Embedded HTTP server (HTML page and a plain-text data endpoint) and a Telnet streaming server
- Modular C++ firmware split into a driver, a network helper and the application

*Embedded systems coursework.*
