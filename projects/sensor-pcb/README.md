# Sensor PCB, Rev 1

A plug-in PCB that mounts any 3-pin sensor module (5 V, GND, signal) to an Arduino without a breadboard, with two status LEDs the firmware drives. It was built first as the **Generator Start Monitor**: an SW-420 vibration module on the board picks up a generator's startup vibration, and an Arduino Uno R4 WiFi sends real-time alerts so you know it's running without checking. The firmware is in [`firmware/`](firmware/).

| 3D view | Layout |
|---|---|
| ![Rev 1 board in EasyEDA's 3D view: blue solder mask, 6-pin ARDCON header, 3-pin sensor socket H1, LED1 and LED2 with R1 and R2](images/sensor-pcb-rev1-easyeda-3d.png) | ![Rev 1 PCB layout in EasyEDA: top-layer traces from ARDCON and H1 to LED1, LED2, R1 and R2](images/sensor-pcb-rev1-easyeda-layout.png) |

*Screenshots from EasyEDA.*

## The generator build

Built as my ENGR 2305 class project. The problem: know whether a standby generator is on or off without walking out to check it.

| In the generator | Inside the enclosure | Alerts on the phone |
|---|---|---|
| ![Monitor in its clear enclosure, mounted inside the generator housing](images/installed-in-generator.jpg) | ![Arduino Uno R4 WiFi, SW-420 module and wiring inside the enclosure](images/build-inside-enclosure.jpg) | ![Arduino IoT Cloud push notifications: VIBRATION DETECTED (ON), Generator is on, and VIBRATION OFF DETECTED](images/phone-alerts.jpg) |

How it came together:

1. **Prototype.** Designed the circuit in Tinkercad, then built it on a breadboard with an Arduino Uno R4 WiFi, the SW-420 vibration module and two LEDs.
2. **Firmware.** Wrote the Arduino C++ sketch in `firmware/` and linked it to Arduino IoT Cloud, which sends push notifications and shows a live ON/OFF dashboard on the phone.
3. **PCB.** Moved the breadboard circuit onto this plug-in board in EasyEDA, so the sensor and LEDs plug straight into the Arduino.
4. **Power.** Runs off the generator's 12 V battery: a battery terminal cable feeds a 12 V to 6 V DC converter, which connects to the Uno's barrel jack through a barrel plug, so it needs no USB power.
5. **Install.** Packed it into a small clear enclosure and mounted it inside the generator housing.

| Tinkercad prototype | Tinkercad schematic |
|---|---|
| ![Tinkercad breadboard: Arduino Uno, vibration sensor and red and green LEDs](images/tinkercad-breadboard-prototype.jpg) | ![Schematic: sensor header H1, Arduino connector J1, LED1 and LED2 with 220 ohm resistors to GND](images/tinkercad-schematic.jpg) |

## Board

| | |
|---|---|
| Size | 50 × 25 mm, 2 mm corner radius |
| Layers | 2 (all routing on top; bottom has pads only) |
| Trace width | 0.254 mm |
| Mounting holes | 4 × 2.03 mm non-plated, one per corner |
| Header holes | 0.89 mm plated (H1 pin 3: 0.92 mm), 2.54 mm pitch |
| Design tool | EasyEDA v6.5.50, Gerbers exported 2025-07-06 |
| Fab | JLCPCB, order 10303046A, July 2025 |

## Pinout

**ARDCON: 1 × 6 header to the Arduino** (pin 1 is the square pad)

| Pin | Silk | Connects to |
|---|---|---|
| 1 | 5V | H1 pin 1 |
| 2 | GRD | H1 pin 2 |
| 3 | DOS | H1 pin 3 (sensor digital output) |
| 4 | DOL | LED1 → R1 → GND |
| 5 | DOL | LED2 → R2 → GND |
| 6 | — | Not connected |

**H1: 1 × 3 socket for the sensor module** (pin 1 is the square pad). Fits any 3-pin module with this pin order; the generator build uses an SW-420.

| Pin | Silk | Signal |
|---|---|---|
| 1 | 5V | 5 V supply |
| 2 | GRD | Ground |
| 3 | DOS | Sensor digital output |

Each LED is driven high from its Arduino pin. The anode faces the header, and the cathode goes through its resistor to ground.

## Rev 1 known issue: LEDs have no ground

The trace that returns both LED circuits to ground ends about **0.16 mm short of H1 pin 2** (the GND pad). The trace end is at (−58.679, 52.964) mm in the Gerber coordinates, 1.07 mm from the pad center, while the pad radius is 0.79 mm. JLC's CAM output in `fab-review/jlc-cam/tl` has the same gap, so every Rev 1 board has it.

What you'll see: 5V, GND and the sensor signal all work, but neither LED lights.

**Fix on Rev 1 boards:** solder a short jumper wire, or a solder bridge, from the end of the LED return trace (just below and right of H1 pin 2) to H1 pin 2.

**Why the design check missed it:** in the schematic, the GND symbol connects only to the two resistors. The header's GRD pin (J1 pin 2 / H1 pin 2) is on its own net (`H1_2`), not on GND. EasyEDA therefore had no GND connection to route to that pad, so neither the ratsnest nor DRC showed it as missing. An earlier layout draft (`easyeda/pcb-early-draft-dadsensor.json`) had the header pin on GND and the trace connected.

**Fix for Rev 2:** in the schematic, put a GND net label on the J1 pin 2 / H1 pin 2 wire. Then update the PCB from the schematic, extend the trace to the center of H1 pin 2, run DRC, and regenerate the Gerbers.

## Other notes for Rev 2

- Pins 4 and 5 are both labeled "DOL" in the silkscreen. Give them different names, for example DOL1 and DOL2.
- The 2.03 mm mounting holes are a tight fit for M2 screws. 2.2 mm is the usual clearance size.

## Firmware

`firmware/vibrationCode_jul16a/` is the Arduino IoT Cloud sketch for an **Arduino Uno R4 WiFi**.

- Reads the SW-420 on **D2** every 3 seconds.
- Calls the generator **running** after 5 high readings in a row (about 15 s) and **stopped** after 5 low readings in a row, so a single bump or a short gap doesn't flip the state.
- Sets the `vibration` and `vibrationOff` cloud properties, which drive the real-time alerts in Arduino IoT Cloud.
- Shows the state locally: green LED on **D12** while running, red LED on **D13** while stopped, and the onboard LED matrix (top half lit = running, fully lit = stopped).

**To build it:** open the sketch in Arduino Cloud (or the Arduino IDE with the `ArduinoIoTCloud` and `Arduino_ConnectionHandler` libraries), create a Thing with two read-only `bool` properties named `vibration` and `vibrationOff`, and put your Wi-Fi name and password in `arduino_secrets.h`. The copy here has those values left blank. Don't commit your real ones.

## Files

| Path | What it is |
|---|---|
| `firmware/vibrationCode_jul16a/` | Arduino Uno R4 WiFi sketch (Arduino IoT Cloud), Wi-Fi credentials left blank |
| `gerbers/` | Fab files as exported from EasyEDA: copper, mask, paste, silkscreen, outline and drill files |
| `gerbers/sensor-pcb-rev1-gerbers.zip` | The same files zipped, ready to upload to a fab |
| `easyeda/schematic-embedded-sensor-mount.json` | EasyEDA schematic (Std Edition 6.5) |
| `easyeda/pcb-rev1-dadsensor-2.json` | EasyEDA PCB layout that was fabricated as Rev 1 |
| `easyeda/pcb-early-draft-dadsensor.json` | Earlier layout draft (50 × 20 mm, 1 × 8 header), not fabricated |
| `images/*.jpg` | Photos and screenshots of the generator build, from my ENGR 2305 presentation |
| `images/sensor-pcb-rev1-easyeda-3d.png`, `-layout.png` | EasyEDA 3D view and layout screenshots |
| `images/sensor-pcb-rev1-copper.png`, `-silkscreen.png` | Layer images from JLC's file check |
| `tools/render_board.py` | Script that renders the board from the EasyEDA PCB file (`python3 tools/render_board.py easyeda/pcb-rev1-dadsensor-2.json <out-dir>`, needs Pillow and NumPy) |
| `fab-review/SENSOR_PCB_20250706180619_Y1.zip` | The original package from JLC, as received |
| `fab-review/jlc-checks/` | JLC's automated file-check results and layer mapping |
| `fab-review/jlc-cam/` | JLC's processed CAM layers (inches, shifted origin) |

To open the EasyEDA files, use **File → Open → EasyEDA...** in EasyEDA Std Edition and choose the .json file.

## Parts

| Ref | Part | LCSC |
|---|---|---|
| J1 (ARDCON) | 1 × 6 male header, 2.54 mm | C190819 |
| H1 | 1 × 3 female header, 2.54 mm | C146690 |
| LED1 | Red LED, 0603 (Everlight 19-217/R6C-AL1M2VY/3T) | C72044 |
| LED2 | Green LED, 0603 (Everlight 19-217/GHC-YR1S2/3T) | C72043 |
| R1, R2 | 220 Ω, 0603 | |
