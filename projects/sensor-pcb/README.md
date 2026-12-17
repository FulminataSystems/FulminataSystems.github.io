# Sensor PCB, Rev 1

Interface board for the **Embedded Vibration Sensor for Generator Monitoring** project. It connects an Arduino to a 3-pin digital sensor module and adds two status LEDs that the firmware drives.

![Rev 1 board, assembled](images/sensor-pcb-rev1-3d.png)

| Top | Bottom |
|---|---|
| ![Rev 1 top](images/sensor-pcb-rev1-top.png) | ![Rev 1 bottom](images/sensor-pcb-rev1-bottom.png) |

*These are renders made from the EasyEDA PCB file in `easyeda/`, not photos. The solder mask color is JLC's default green.*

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

**Why the design check missed it:** in the schematic, the GND symbol connects only to the two resistors. The header's GRD pin (J1 pin 2 / H1 pin 2) is on its own net (`H1_2`), not on GND. EasyEDA therefore had no GND connection to route to that pad, so neither the ratsnest nor DRC showed it as missing. An earlier layout draft (`easyeda/pcb-early-draft-dadsensor.json`) had the header pin on GND and the trace connected.

**Fix for Rev 2:** in the schematic, put a GND net label on the J1 pin 2 / H1 pin 2 wire. Then update the PCB from the schematic, extend the trace to the center of H1 pin 2, run DRC, and regenerate the Gerbers.

## Other notes for Rev 2

- Pins 4 and 5 are both labeled "DOL" in the silkscreen. Give them different names, for example DOL1 and DOL2.
- The 2.03 mm mounting holes are a tight fit for M2 screws. 2.2 mm is the usual clearance size.

## Files

| Path | What it is |
|---|---|
| `gerbers/` | Fab files as exported from EasyEDA: copper, mask, paste, silkscreen, outline and drill files |
| `gerbers/sensor-pcb-rev1-gerbers.zip` | The same files zipped, ready to upload to a fab |
| `easyeda/schematic-embedded-sensor-mount.json` | EasyEDA schematic (Std Edition 6.5) |
| `easyeda/pcb-rev1-dadsensor-2.json` | EasyEDA PCB layout that was fabricated as Rev 1 |
| `easyeda/pcb-early-draft-dadsensor.json` | Earlier layout draft (50 × 20 mm, 1 × 8 header), not fabricated |
| `images/sensor-pcb-rev1-3d.png`, `-top.png`, `-bottom.png` | Renders made from the Rev 1 PCB file |
| `images/sensor-pcb-rev1-copper.png`, `-silkscreen.png` | Layer images from JLC's file check |
| `tools/render_board.py` | Script that makes the renders (`python3 tools/render_board.py easyeda/pcb-rev1-dadsensor-2.json images`, needs Pillow and NumPy) |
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
