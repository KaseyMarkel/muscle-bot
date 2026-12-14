# muscle-bot

A plan for a small 3D-printed robot finger moved by artificial muscles: nitinol shape memory alloy (SMA) wire that shortens when an ESP32 sends current through it.

**Status:** design v0.2. Nothing built yet. Five rounds of simulation changed the design; the story is in **[the write-up](docs/writeup.md)**, with seven figures. The firmware passes simulated tests but hasn't run on a real ESP32.

## What's here

- [Write-up: five rounds on paper](docs/writeup.md): what the simulations found and how each round changed the design
- [Design doc](docs/design.md): compares nitinol wire, twisted-coiled polymer (TCP) nylon and pneumatic McKibben muscles; why nitinol for v0; finger and forearm layout; sizing; safety; build and test plan
- [Parts list](docs/parts-list.md): about $110 for everything, or about $45 if you have an ESP32, supply and filament
- [ESP32 firmware v0.2](firmware/muscle_finger/muscle_finger.ino): estimates the wire temperature as it runs, curls fast, holds without overheating, optional knuckle sensor, temperature cap and timeouts
- [Simulation](sim/) and [figures](figures/): the thermal model, the five rounds, and the scripts that draw every figure
- [Sizing calculator](tools/sma_calc.py): the v0.1 hand calculation
- [Where to get it made](docs/fabrication.md): makerspaces near San Francisco and online print services with prices
- [References and citation check](docs/references.md)

## Quick numbers

Two 300 mm strands of 0.008 in Flexinol at 5 V, return band preloaded to 3.5 N: about 1.1 A, about 10.7 mm of travel, about 150° of total finger curl, about 0.33 N at the fingertip when it closes on something, 1.8 to 3.6 s to curl and about 3 s to let go (simulated).

Redraw every figure with `pip install numpy matplotlib` and `cd sim && python3 make_figures.py` (a few minutes).

## Try the firmware

Open [`muscle_finger.ino`](firmware/muscle_finger/muscle_finger.ino) in the Arduino IDE with the ESP32 board package (core 3.x), set `MUSCLE_PIN` for your board, upload, and type `f`, `r` or `s` in the serial monitor at 115200 baud.

The wire gets hot. Read the [safety section](docs/design.md#6-safety) first.

## Licence

[MIT](LICENSE)

---
Made by Kasey Markel & Claude Opus 5.5
