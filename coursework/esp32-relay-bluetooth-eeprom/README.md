# ESP32 Relay Controller (Serial, Bluetooth, EEPROM)

An ESP32 switches a 12 V load through a relay driven by a BJT. You control it from the serial monitor or a Bluetooth terminal app, and the relay state is saved to EEPROM so it comes back the same after a reset or power loss.

## Commands

| Send | Action |
|---|---|
| `1` | Relay ON |
| `0` | Relay OFF |
| `S` | Report current state |

Every change is saved to EEPROM and confirmed with a `[SERIAL]` or `[BT]` tag showing where the command came from.

## Circuit

- ESP32 GPIO 13 drives an NPN transistor through a base resistor, and the transistor switches the relay coil
- A flyback diode across the relay coil protects the transistor when the coil turns off
- The load (an LED with a 470 ohm series resistor) runs from a 12 V bench supply through the relay's **NO** (normally open) contact
- GPIO 2 (onboard LED) mirrors the relay state as a status light

## Build

PlatformIO: open the folder, then Build and Upload. Serial monitor runs at 115200 baud. The Bluetooth device name is `ESP32_Relay`.

## Known issue

Serial control and EEPROM persistence work. During testing, the board didn't show up in a Bluetooth scan from an iPhone. The ESP32 uses Bluetooth Classic (SPP), which iPhones don't support, so test the Bluetooth side from an Android phone or a PC with a serial Bluetooth terminal app.

## Skills shown

- Bluetooth Classic (SPP) serial link alongside USB serial, with one command parser for both
- Non-volatile state in the ESP32's emulated EEPROM (flash), restored on boot
- Driving an inductive load safely: BJT low-side switch with a flyback diode
- Switching a 12 V circuit from 3.3 V logic through a relay

*Embedded systems coursework.*
