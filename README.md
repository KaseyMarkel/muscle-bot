# muscle-bot

A plan for a small 3D-printed robot finger moved by artificial muscles: nitinol shape memory alloy (SMA) wire that shortens when an ESP32 sends current through it.

**Status:** design v0.1. Nothing built yet. The firmware passes a simulated test but hasn't run on a real ESP32.

## What's here

- [Design doc](docs/design.md): compares nitinol wire, twisted-coiled polymer (TCP) nylon and pneumatic McKibben muscles; why nitinol for v0; finger and forearm layout; sizing; safety; build and test plan
- [Parts list](docs/parts-list.md): about $110 for everything, or about $45 if you have an ESP32, supply and filament
- [ESP32 firmware](firmware/muscle_finger/muscle_finger.ino): flex, hold, relax and optional position control over serial, with a heat limit and a hard timeout
- [Sizing calculator](tools/sma_calc.py): change the wire, length or moment arm and see the force, travel and current
- [Where to get it made](docs/fabrication.md): makerspaces near San Francisco and online print services with prices
- [References and citation check](docs/references.md)

## Quick numbers

Two 300 mm strands of 0.008 in Flexinol at 5 V: about 1.1 A, about 10 N of tendon pull, about 10.5 mm of travel, about 150° of total finger curl, about 1 s to curl and 2 s to relax. Run `python3 tools/sma_calc.py` to reproduce.

## Try the firmware

Open [`muscle_finger.ino`](firmware/muscle_finger/muscle_finger.ino) in the Arduino IDE with the ESP32 board package (core 3.x), set `MUSCLE_PIN` for your board, upload, and type `f`, `r` or `s` in the serial monitor at 115200 baud.

The wire gets hot. Read the [safety section](docs/design.md#6-safety) first.

## Licence

[MIT](LICENSE)

---
Made by Kasey Markel & Claude Opus 5.5
