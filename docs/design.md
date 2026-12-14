# Design: a 3D-printed finger driven by nitinol muscle wire

Version 0.1, December 14, 2026. Nothing here has been built yet. Numbers marked *guess* are design assumptions to check on the bench.

## 1. Goal

A small, quiet, all-electric limb that a hobbyist can build in a weekend: one 3D-printed finger with three joints that curls when an ESP32 says so and straightens when it stops. It should be a platform for comparing artificial muscle types later, not a strong gripper.

Targets:

| Target | Value | Why |
|---|---|---|
| Total flexion | about 150° across three joints | enough to look like a finger curling |
| Fingertip force | about 0.5 N | light touch, not grip |
| Curl time | about 1 s | feels responsive |
| Relax time | a few seconds is fine for v0 | limited by wire cooling |
| Power | 5 V USB-class supply | no high voltage |

## 2. Which muscle?

Three candidates from the brief. The table uses the sources in [references.md](references.md); where I couldn't find a number I could check, it says so.

| | Nitinol shape memory alloy (SMA) wire | Twisted-coiled polymer (TCP) nylon | Pneumatic McKibben muscle |
|---|---|---|---|
| How it works | Heat (by current) makes the wire shrink back to a remembered shorter length | Twisted, coiled, heat-set nylon contracts when heated | Air pressure inflates a tube inside a braided sleeve, which shortens it |
| Stroke | Contracts "typically 2% to 5%" of its length ([Images SI](https://imagesco.com/nitinol/wire.html)); a 2024 review table lists 4 to 8% ([Matharu 2024](https://doi.org/10.3390/biomimetics9080458)). I design for 3.5% | Up to 49% in the original paper ([Haines 2014](https://doi.org/10.1126/science.1246906)); 17 to 53% across later builds ([Matharu 2024](https://doi.org/10.3390/biomimetics9080458)) | About 25 to 35% ([Chou & Hannaford 1996](https://doi.org/10.1109/70.481753)) |
| Force | High for its size: a 0.008 in (0.2 mm) wire is rated for 590 g pull ([Dynalloy data](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf)) | About 1.5 to 2 MPa stress in the review table ([Matharu 2024](https://doi.org/10.3390/biomimetics9080458)); real force depends a lot on how it was made | Highest: 110 N from one 14 cm muscle at 5 bar ([Chou & Hannaford](https://apps.dtic.mil/sti/pdfs/ADA299458.pdf)) |
| Speed | About 1 s to contract at rated current; 2.2 s to relax for 0.008 in high-temperature wire in still air ([Dynalloy data](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf)) | Slow in air because nylon cools slowly; one build in the review was tested at 0.009 Hz in air ([Matharu 2024](https://doi.org/10.3390/biomimetics9080458)) | Fast: tension rises in about 30 ms ([Chou & Hannaford](https://apps.dtic.mil/sti/pdfs/ADA299458.pdf)) |
| Efficiency | Low. Thermal actuators waste most input as heat. I didn't find a primary source I could check for an exact figure, so I give none | About 1% in the original work, as reported by [Matharu 2024](https://doi.org/10.3390/biomimetics9080458) | 32 to 49% theoretical for the muscle itself at 5 bar, with real values lower ([Chou & Hannaford](https://apps.dtic.mil/sti/pdfs/ADA299458.pdf)). That excludes the compressor, which I expect to dominate losses (my inference, not checked) |
| Lifetime | "Tens of millions of cycles" if kept within the guidelines ([Dynalloy data](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf)) | 90,000 cycles for one coated build, others far fewer ([Matharu 2024](https://doi.org/10.3390/biomimetics9080458)) | Not checked |
| Cost to start | About $20 for 5 m of wire | A few dollars of fishing line and conductive thread, plus a twisting rig and an oven | Pump, valves, sleeve and tubing; my rough guess is $50 to $100 (prices not checked) |
| Effort | Buy it, crimp it, done | Make it yourself: twist with a motor, coil, then anneal at 165 °C for 3 hours, three times, in one recent method ([Tavkari & Davidson 2023](https://arxiv.org/pdf/2308.06234)). Results vary between batches | Easy muscles, but plumbing, valves and pressure safety |
| Safety | Wire runs at roughly 70 to 100 °C (burn risk, can soften PLA plastic). Low voltage | Similar heat (100 to 120 °C at 5 V in [Tavkari & Davidson](https://arxiv.org/pdf/2308.06234)); conductive thread can short | Stored pressure can burst a tube; wear eye protection. Pumps are noisy |
| Electrically actuated? | Yes, directly | Yes, through a heater thread | Only indirectly, through a pump |

### Pick: nitinol wire for v0

1. **It is the only option you can buy ready to work.** TCP muscles need a fabrication process with real batch-to-batch variance, which would turn a robot project into a materials project.
2. **It keeps the build electrical and quiet.** McKibben muscles are stronger and faster but bring a compressor, valves and tubing, which is a bigger project than the finger itself.
3. **Its weaknesses fit a finger.** The small stroke is handled by a long wire folded around an idler pulley (section 3), and slow relaxing is acceptable for a demo.
4. **It drives straight from your ESP32** through a $4 MOSFET (metal oxide semiconductor field-effect transistor) switch board.

What would change my mind: if you want a whole arm lifting real weight, McKibben is the better path. If you want the cheapest possible muscle with big stroke and enjoy process tinkering, try TCP as a side experiment (section 8).

## 3. Mechanical design

```
   elbow end                                     wrist end           finger
   ┌──────────────────────────────────────────────┐
   │ (idler)◄══ SMA wire, 150 mm out ═══ anchor(+5V)│
   │   ◯                                            │  tendon
   │    ╚════ SMA wire, 150 mm back ═══► shuttle ───┼──────────►  ◯──◯──◯ tip
   │                                    (GND lead)  │            MCP PIP DIP
   └──────────────────────────────────────────────┘   extensor elastic on the back
```

- **Forearm:** a printed channel about 170 mm long. Each SMA strand starts at a fixed anchor near the wrist, runs 150 mm toward the elbow, wraps around an idler pulley (a 623ZZ ball bearing, which also keeps hot wire off the plastic), and comes back 150 mm to a sliding *shuttle*. When the wire shortens, the shuttle slides toward the elbow and pulls the tendon. Both electrical connections sit at the wrist end: +5 V on the anchor, and the switched ground on a flexible lead to the shuttle.
- **Two strands in parallel**, each its own 300 mm loop, share the shuttle. Two thin wires cool faster than one thick wire of the same strength (0.008 in relaxes in 2.2 s; 0.012 in takes 6 s, per Dynalloy).
- **Finger:** three phalanges (about 35, 25 and 15 mm) on 3 mm steel pins, with a flexor channel on the palm side giving about 4 mm moment arm at each joint. One tendon of braided polyethylene fishing line runs through all three joints to the fingertip.
- **Return:** a thin elastic cord or small extension springs along the back of the finger straighten it when the wire cools. This also stretches the cool wire back to length, which nitinol needs.
- **Materials:** print in PETG, not PLA, near the wire, and route the hot wire through PTFE (polytetrafluoroethylene, Teflon) tube where it touches plastic. PLA starts to soften around 60 °C, below the wire's working temperature (general knowledge; I didn't check a specific source).

### Sizing

[`tools/sma_calc.py`](../tools/sma_calc.py) does this math; change the assumptions at the top and re-run.

| Quantity | Value |
|---|---|
| Wire | Flexinol 0.008 in, high-temperature (90 °C) grade, 2 strands × 300 mm |
| Resistance | 9.4 Ω per strand |
| Current at 5 V | 529 mA per strand, 1.06 A total (Dynalloy's 1 s figure is 610 mA, so expect a bit slower than 1 s) |
| Heating power | 5.3 W while fully on |
| Tendon force | about 9.8 N, after a *guessed* 15% friction loss |
| Tendon travel | 10.5 mm at 3.5% strain |
| Total flexion | about 150° at a 4 mm moment arm |
| Fingertip force | about 0.44 N with the finger straight, after a *guessed* 1.5 N return spring |
| Relax time | about 2.2 s (datasheet, still air) |

The biggest uncertainties are friction at the idler and tendon channels, and how much strain the wire really gives under this load. Bench-test one strand with a hanging weight before printing the finger.

## 4. Electronics

- ESP32 board (any; the parts list links the Adafruit ESP32 Feather V2).
- Adafruit MOSFET Driver (product 5648): rated 1.5 A continuous with 3 V logic input, with a flyback diode on board. One board per muscle.
- 5 V, 4 A supply. The finger needs about 1.1 A; the rest is headroom for a second muscle.
- Optional: a 10 kΩ potentiometer as the knuckle pin for position feedback, or an AS5600 magnetic angle sensor.

Wiring: supply +5 V → wire anchor; shuttle lead → MOSFET driver output; driver ground → supply ground and ESP32 ground; ESP32 GPIO 27 → driver signal.

## 5. Control

[`firmware/muscle_finger/muscle_finger.ino`](../firmware/muscle_finger/muscle_finger.ino) drives the muscle with 20 kHz PWM (pulse-width modulation):

- **Flex:** full power for about 1.2 s to contract, then drop to a lower *hold* duty (35%, a guess to tune) that keeps the wire warm without overheating.
- **Relax:** power off; the elastic straightens the finger as the wire cools.
- **Position mode (optional):** with a knuckle potentiometer fitted, a PI (proportional-integral) loop sets the duty to reach a target curl.
- **Safety in software:** a running heat estimate cuts power if the wire has been driven hard for too long, and a hard 20 s limit relaxes the muscle. These are not a substitute for a fused supply and watching it.

I checked the sketch's logic by compiling it against a small mock of the Arduino functions and simulating a flex, a hold and an overheat. It has **not** been compiled with the real Arduino-ESP32 core or run on hardware.

## 6. Safety

- The wire gets hot enough to burn skin. Don't touch it while powered and for a few seconds after.
- Keep hot wire off PLA and away from anything flammable. Use PTFE tube and metal pulleys.
- Don't power it unattended. Add an inline fuse or polyfuse on the supply (around 2 A).
- Don't over-stretch the cool wire or load it beyond the datasheet pull force; that shortens its life ([Dynalloy data](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf)).
- Don't solder nitinol directly; crimp it. Solder doesn't wet it well and heat can damage its memory (common practice; I didn't find a manufacturer quote to cite).

## 7. Build and test plan

1. **Single-strand bench test.** Hang a 500 g weight from 300 mm of wire, power it at 5 V through the MOSFET, and measure stroke with a ruler or calipers. Expect about 10 mm. This checks the two biggest assumptions before any printing.
2. **Forearm with idler.** Print the forearm, fit the bearing, repeat the test through the idler, and measure the loss to friction.
3. **Finger.** Print the phalanges, thread the tendon, tune the elastic so the finger straightens fully but doesn't steal too much force.
4. **Tune the firmware.** Shortest flex pulse that gives a full curl; lowest hold duty that keeps it curled.
5. **Optional feedback.** Add the knuckle potentiometer and try position mode.

## 8. Next versions

- **v1, TCP side-by-side:** make a TCP muscle and swap it into the same forearm and firmware (the MOSFET drives a heater thread the same way). Compare stroke, speed and repeatability directly.
- **v2, antagonist pair:** a second muscle for extension instead of elastic, which could make relaxing faster.
- **v3, McKibben arm:** if you want strength, a small pneumatic elbow with a 12 V pump and two solenoid valves.
- **CAD:** parametric OpenSCAD or Onshape models for the forearm and phalanges. Not started.
