# Sensor PCB, Rev 1

Interface board for the **Embedded Vibration Sensor for Generator Monitoring** project. It connects an Arduino to a 3-pin digital sensor module and adds two status LEDs that the firmware drives.

![Rev 1 top copper](images/sensor-pcb-rev1-copper.png)

| | |
|---|---|
| Size | 50 × 25 mm, 2 mm corner radius |
| Layers | 2 (all routing on top; bottom has pads only) |
| Trace width | 0.254 mm |
| Mounting holes | 4 × 2.03 mm non-plated, one per corner |
| Header holes | 0.89 mm plated (H1 pin 3: 0.92 mm), 2.54 mm pitch |
| Design tool | EasyEDA v6.5.50, Gerbers exported 2025-07-06 |
| Fab | JLCPCB, order 10303046A, July 2025 |

![Rev 1 silkscreen](images/sensor-pcb-rev1-silkscreen.png)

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

**H1: 1 × 3 header to the sensor module** (pin 1 is the square pad)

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

**Fix for Rev 2:** extend the trace to the center of H1 pin 2 in EasyEDA and regenerate the Gerbers.

## Other notes for Rev 2

- Pins 4 and 5 are both labeled "DOL" in the silkscreen. Give them different names, for example DOL1 and DOL2.
- The 2.03 mm mounting holes are a tight fit for M2 screws. 2.2 mm is the usual clearance size.

## Files

| Path | What it is |
|---|---|
| `gerbers/` | Fab files as exported from EasyEDA: copper, mask, paste, silkscreen, outline and drill files |
| `gerbers/sensor-pcb-rev1-gerbers.zip` | The same files zipped, ready to upload to a fab |
| `images/` | Board renders from JLC's file check |
| `fab-review/SENSOR_PCB_20250706180619_Y1.zip` | The original package from JLC, as received |
| `fab-review/jlc-checks/` | JLC's automated file-check results and layer mapping |
| `fab-review/jlc-cam/` | JLC's processed CAM layers (inches, shifted origin) |

The EasyEDA source project and schematic are not in this folder yet.
