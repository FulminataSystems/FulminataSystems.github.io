# Drone Claw + NFC Controller, Rev A

Payload controller for the **Autonomous Drone Claw and NFC Payload** project. It takes power from the drone's LiPo, makes a 5 V rail for an ESP32 and three NFC readers and a 7.5 V rail for the claw servo, and breaks out every spare ESP32 pin for debugging.

> **Status: Rev A, not yet ordered.** The layout is complete, ERC and DRC are clean in KiCad 9, and the open items below still need to be closed before it goes to fab.

![Rev A top view (3D render, bare board)](images/drone-claw-nfc-revA-top.png)

## Team poster

[Fall 2026 senior design poster (PDF)](docs/AVC-2026-team-poster.pdf) for the UT Dallas CS 4485 / ECE 4388 Raytheon Autonomous Vehicle Competition team. The poster covers the whole team's drone. This repo documents only my part of it: the claw and NFC payload board (the ESP32 "MCU Bridge" with its servo/gripper and NFC reader on the poster's block diagram).

| | |
|---|---|
| Size | 127.71 × 83.11 mm, 3 mm corner radius, 1.6 mm FR-4 |
| Layers | 2, GND pour on both sides |
| Mounting | 3 × 3.2 mm (M3) holes at (24.59, 5.28), (117.75, 12.04), (117.70, 73.86) mm from the bottom-left corner |
| Input | 4S/5S LiPo, 13.2–21 V, through J3 (5.08 mm screw terminal) from an XT60 pigtail |
| Rails | +5 V from LM2596S-5 (U1), +7.5 V from LM2596S-ADJ (U2) |
| Controller | ESP32 NodeMCU-32S (38-pin) in socket headers J1/J2 |
| Loads | 3 × NFC readers (NFC1–3) on 5 V, claw servo (CLAW1) on 7.5 V |
| Design tool | KiCad 9.0 |

## Power

1. **J3** battery in → **F1** 5 A fuse → net **AfterFuse**
2. **D7** SMAJ22A TVS from AfterFuse to GND (22 V standoff, so max 5S)
3. AfterFuse → **U1** LM2596S-5 → **+5 V** (NFC readers, optional ESP32 feed through JP1)
4. AfterFuse → **U2** LM2596S-ADJ → **+7.5 V** (servo)

U2 feedback: R1 = 1.00 kΩ, R2 = 5.11 kΩ → V<sub>out</sub> = 1.23 × (1 + 5.11 / 1.00) ≈ 7.52 V, with C5 = 2.2 nF feedforward across R2. Catch diodes are 1N5822, inductors are 68 µH, and each rail has 470 µF / 220 µF electrolytic bulk plus 100 nF ceramics at the loads.

There's no reverse-polarity FET. A reversed battery forward-biases D7 and blows F1. The XT60 pigtail is keyed, so that's unlikely.

### Simulation

ngspice with a behavioral LM2596 model (150 kHz voltage-mode PWM, 4.5 A current limit, **not** TI's model). Load steps: 5 V rail 0.3 → 1.0 A, 7.5 V rail 0.15 → 2.5 A.

| V<sub>in</sub> | Rail | Ripple | Peak i<sub>L</sub> | Efficiency | Load-step dip |
|---|---|---|---|---|---|
| 13.2 V | 5 V | 45 mV | 1.15 A | 86.3% | 0.147 V |
| 13.2 V | 7.5 V | 15 mV | 2.64 A | 85.3% | 0.12 V |
| 16.8 V | 5 V | 53 mV | 1.18 A | 87.0% | 0.147 V |
| 16.8 V | 7.5 V | 22 mV | 2.70 A | 86.4% | 0.109 V |
| 21.0 V | 5 V | 58 mV | 1.20 A | 87.3% | 0.147 V |
| 21.0 V | 7.5 V | 27 mV | 2.74 A | 87.3% | 0.105 V |

The model shows 0.8–0.9 V of startup overshoot on the 5 V rail, which comes from its simplified compensation. Measure it on real hardware.

## ESP32 pinout

| Function | ESP32 pin | Header |
|---|---|---|
| Servo PWM | IO17 | CLAW1 pin 3 (SIG – 7.5V – GND) |
| NFC I²C SCL, shared | IO23 | NFC1–3 pin 4 |
| NFC1 SDA | IO21 | NFC1 pin 3 |
| NFC2 SDA | IO19 | NFC2 pin 3 |
| NFC3 SDA | IO18 | NFC3 pin 3 |
| EN | EN | EN1 socket (external reset) |

NFC headers are SCL – SDA – 5V – GND. Each reader gets its own SDA line with a shared SCL, so three readers with the same I²C address can be talked to one at a time. Every other usable GPIO is broken out to a labeled single socket (G0–G39, 3V3, GND1–3). The flash pins (CLK, D0–D3, CMD) are left unconnected.

**JP1** (solder jumper, open by default, silkscreen "5V: BRIDGE ONLY W/O USB") feeds the board's +5 V to the NodeMCU's 5 V pin. Bridge it only when the ESP32 runs without USB. Never bridge it with USB plugged in, or the board will back-feed the USB host.

**Status LEDs:** D5 = ESP 5V, D4 = 5V, D3 = 7.5V, D6 = BATT (from AfterFuse).

## Assembly

SMD parts are placed by JLCPCB (Economic PCBA). Electrolytics, the 1N5822 diodes, J1–J3, CLAW1, NFC1–3 and the single sockets are hand-soldered. Those parts are flagged "exclude from BOM/POS" in the PCB on purpose. That creates 11 schematic-parity warnings, so **don't run Update PCB from Schematic (F8)**, which would undo the flags.

| Ref | Part | LCSC |
|---|---|---|
| U1 | LM2596S-5 | C116713 |
| U2 | LM2596S-ADJ | C1355333 |
| L1, L2 | 68 µH 12 × 12 mm | C5155055 |
| D7 | SMAJ22A | C148220 |
| F1 | 0451005.MRL 5 A very-fast (or 0452005.MRL slow-blow, C66503) | C48467 |
| D3–D6 | LED 0805 | C84256 |
| R1, R4, R6 | 1 kΩ 0805 | C17513 |
| R2 | 5.11 kΩ 1% 0805 | C27834 |
| R5 | 4.7 kΩ 0805 | C17673 |
| R7 | 10 kΩ 0805 | C17414 |
| C5 | 2.2 nF 0805 | C28260 |
| C6, C8–C10 | 100 nF 0805 | C49678 |

| Hand-soldered | Part |
|---|---|
| C1, C2, C4 | 470 µF 35 V, Nichicon UHW1V471MPD1TD (10 × 16 mm) |
| C3 | 220 µF 35 V, Rubycon 35ZLH220MEFC8X11.5 |
| C7 | 220 µF, Panasonic EEE-FTE221XAP (6.3 × 7.7 mm SMD) |
| D1, D2 | Vishay 1N5822-E3/54 |
| J1, J2, single sockets | Sullins PPTC191LFBN-RC (cut to length) |
| J3 | Phoenix 1729128 |
| CLAW1, NFC1–3 | Sullins PRPC040SAAN-RC male header |

## Enclosure

`enclosure/enclosure.py` is a CadQuery script that builds a two-part case from the board's own coordinates. The STEP and STL files in that folder are its output.

- Outer size 145.7 × 101.1 × 34.4 mm, 2.4 mm walls, 22 mm of headroom above the board
- M3 heat-set inserts in four corner columns (bolt pattern 136.71 × 92.11 mm) for the lid and for frame mounting
- Standoffs at H1–H3 plus a support post at the top-left corner
- Cutouts for USB, J3 and the four status LEDs; screwdriver holes over J3; cable windows over the NFC/claw headers and both GPIO columns; vents over the regulators
- Print the lid upside down (`Enclosure_Lid_print.stl`). PETG or ASA is best; PLA works in a light color with 4 walls and ≥40% infill.

## Open items before ordering

- [ ] Fill in missing schematic values: F1 (fuse rating), C6 and C8–C10 (100 nF), C7 (220 µF). Change C4 from 25 V to 35 V to match the part being bought.
- [ ] Decide F1: keep the very-fast 0451005 or switch to the slow-blow 0452005. The slow-blow is recommended because of plug-in inrush into ~940 µF.
- [ ] Shorten the switching loops: input caps C2/C1 are 15 mm and 23 mm from the regulator V<sub>in</sub> pins, and the axial 1N5822 leads are 15 mm apart. Move the caps in, or plan SMD Schottkys for Rev B.
- [ ] Confirm L1/L2 saturation current is ≥ 3.5 A, and check LCSC stock.
- [ ] Measure the NodeMCU-32S header spacing against J1–J2 (22.86 mm).
- [ ] Measure the NFC readers' idle SDA voltage on 5 V to confirm the I²C pull-ups stay at 3.3 V.
- [ ] Make the small silkscreen text at the logo at least 0.8 mm tall.
- [ ] Refill zones, run DRC, regenerate the Gerber/BOM/CPL set with the JLC plugin, and recheck the placement preview (U1, U2, D7, LEDs, F1).
- [ ] Enclosure: repair the lid STL (not watertight), widen the standoffs to 8 mm for the inserts, and check that J3's wire entry faces the right-hand wall and the USB cutout height before printing.

## Rev B ideas

- UART header to the flight computer, battery voltage sense, servo current sense (INA226)
- Load switches on the servo and NFC rails, so a hung reader can be power-cycled
- Servo signal: 220 Ω series resistor and 100 kΩ pull-down
- Synchronous buck (e.g. TI LMR33630), thermal vias, all-SMD capacitors
- Soldered ESP32-S3 module with USB-C, a smaller board and locking connectors

## Files

| Path | What it is |
|---|---|
| `kicad/` | KiCad 9 project: `Drone_CandNFC_Sol_V1.kicad_pro`, top sheet, `power`, `espAndSignal` and `debug` sheets, and the PCB |
| `docs/Drone_CandNFC_Sol_V1_schematic.pdf` | Full schematic, all sheets |
| `Drone_CandNFC_Sol_V1_BOM.csv` | BOM exported from the schematic |
| `gerbers/` | Gerbers and drill file generated with `kicad-cli` from the Rev A layout above, plus `drone-claw-nfc-revA-gerbers.zip`. **For review only:** regenerate with the JLC plugin before ordering. |
| `images/` | 3D renders of the bare board (top and angled) |
| `enclosure/` | CadQuery source, STEP (base, lid, assembly with board reference) and print-ready STL |
