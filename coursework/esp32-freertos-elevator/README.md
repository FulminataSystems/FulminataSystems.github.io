# ESP32 FreeRTOS 5-Floor Elevator Controller

A 5-floor elevator controller on an ESP32, built with FreeRTOS. Each floor has a hall call button and a door LED. The elevator uses directional collective control: it keeps moving in one direction, stopping at every requested floor, until there are no more calls ahead, then reverses.

## How it works

Three tasks, all pinned to core 1:

| Task | Priority | Job |
|---|---|---|
| `buttonTask` | 3 | Polls the 5 buttons every 20 ms, debounces them (50 ms), and sends a floor number to a queue on each press |
| `requestTask` | 2 | Reads the queue and sets that floor's bit in the shared `callFlags` bitmask |
| `elevatorTask` | 1 | The state machine: picks a direction, moves one floor per second, opens the door (LED on for 1.5 s) at requested floors, and reverses when nothing is left ahead |

Shared state (`callFlags`, `currentFloor`, `direction`) is protected by a mutex. Pending calls are stored as a `uint8_t` bitmask, so checking for calls above or below is a single shift and mask (`hasAbove` / `hasBelow`) instead of a loop.

## Rules it follows

- 1 s travel time between adjacent floors
- Door LED on for 1.5 s at each serviced floor
- Only hall calls (no in-cab floor selection), so direction is set by where pending calls are
- Idle at the current floor with all LEDs off when no calls are pending

## Hardware

| Floor | Button (INPUT_PULLUP, active LOW) | Door LED (active HIGH) |
|---|---|---|
| 1 | GPIO 12 | GPIO 13 |
| 2 | GPIO 16 | GPIO 14 |
| 3 | GPIO 17 | GPIO 21 |
| 4 | GPIO 18 | GPIO 22 |
| 5 | GPIO 19 | GPIO 23 |

Each LED needs a series current-limiting resistor (220 to 330 ohms).

## Build

PlatformIO (VS Code): open the folder, then Build and Upload. Serial monitor runs at 115200 baud and logs button presses, moves and door events.

## Skills shown

- FreeRTOS: three prioritized tasks pinned to one core, a queue between producer and consumer, and a mutex around shared state
- Finite state machine design (directional collective scheduling)
- Software button debouncing and bit-mask request tracking
- GPIO input with pull-ups and LED output on an ESP32

*Embedded systems coursework.*
