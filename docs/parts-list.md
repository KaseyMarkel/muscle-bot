# Parts list

Prices and stock as I read them on December 14, 2026. Some pages came back as stored copies from October to December 2026, so check before buying. Nothing has been ordered.

## Core build (one finger, one muscle)

| # | Part | Qty | Price each | Link | Notes |
|---|---|---|---|---|---|
| 1 | Flexinol muscle wire, 0.008 in, HT (90 °C) | 5 m | $19.81 (sale; list $28.25) | [RobotShop](https://www.robotshop.com/products/dynalloy-flexinol-008-ht-actuator-wire) | In stock. Enough for many 300 mm strands. Also sold per foot at $2.50 by [Images SI](https://imagesco.com/nitinol/wire.html) |
| 2 | Adafruit MOSFET Driver (product 5648) | 2 | $3.95 | [Adafruit](https://www.adafruit.com/product/5648) | In stock. 1.5 A continuous, works from 3.3 V logic. Second one is a spare or for a second muscle |
| 3 | ESP32 board: Adafruit ESP32 Feather V2 | 1 | $19.95 | [DigiKey](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5400/16129667) | 1,392 in stock. Skip if you already have an ESP32 |
| 4 | 5 V 4 A power supply, 2.1 mm barrel | 1 | $14.99 | [Micro Center](https://www.microcenter.com/product/456255/5v-4a-4000ma-switching-power-supply) | Ships in 5 to 7 business days. Out of stock at [Adafruit](https://www.adafruit.com/products/1466) ($14.95) |
| 5 | Barrel jack to screw terminal adapter | 1 | about $2 | generic | Price not checked |
| 6 | 623ZZ ball bearings (3 mm bore) | 4 | about $1 | generic | Idler pulleys and tendon turns. Price not checked |
| 7 | Braided polyethylene fishing line, 30 to 50 lb | 1 m | about $10 per spool | generic | Tendon. Price not checked |
| 8 | PTFE tube, 2 mm inside, 4 mm outside | 0.5 m | about $8 per metre | generic | Keeps hot wire off plastic. In v0.2 it also lines the finger's tendon channels to cut friction. Price not checked |
| 9 | Thin elastic cord or small extension springs | a few | about $6 | generic | Finger return. Price not checked |
| 10 | Copper or aluminium crimp sleeves, 0.6 to 0.8 mm | 10 | about $6 per 100 | generic | Wire terminations. Price not checked |
| 11 | 3 mm steel pins, M3 screws and nuts | a few | about $8 | generic | Joints and anchors. Price not checked |
| 12 | PETG filament | about 50 g | about $20 per kg | generic | Or use a print service, see [fabrication.md](fabrication.md) |
| 13 | Inline fuse or 2 A polyfuse | 1 | about $2 | generic | Price not checked |

**Estimated total:** about $110 buying everything above, or about $45 if you already have an ESP32, a 5 V supply, filament and hardware. The generic lines are my estimates, not looked-up prices.

## Optional

| Part | Price | Link | Use |
|---|---|---|---|
| 10 kΩ rotary potentiometer | about $1 | generic | **Recommended in v0.2.** Knuckle angle feedback; in simulation it raised working builds from 86% to 93%. Price not checked |
| Adafruit AS5600 magnetic angle sensor + small diametric magnet | not checked | [Adafruit guide](https://learn.adafruit.com/adafruit-as5600-magnetic-angle-sensor/overview) | Cleaner position feedback than a pot |
| 6 V supply, 3 A (instead of 5 V) | not priced | generic | Fallback only if the bench test shows slow curls. Simulated: 97% of builds work. Set `V_SUPPLY` to 6 in the firmware |

## For the later comparison builds (rough, not looked up)

- **TCP muscle:** 0.4 mm nylon monofilament fishing line and silver-coated conductive yarn, the materials used by [Tavkari & Davidson 2023](https://arxiv.org/pdf/2308.06234); a small DC motor to twist; an oven for annealing. Under $30 in materials, my guess.
- **McKibben muscle:** silicone tube, braided PET (polyethylene terephthalate) sleeve, 12 V mini diaphragm pump, two or three 12 V solenoid valves, a pressure sensor and a 12 V supply. About $50 to $100, my guess.

**v0.2 note:** a third strand on one MOSFET board would draw about 1.6 A at 5 V, over the board's 1.5 A rating. Run a third strand from the second board.
