# Five rounds on paper: simulating a muscle-wire finger before building it

*Design v0.2 · firmware v0.2 · nothing has been built yet*

This is the story of taking a first-draft robot finger, one driven by nitinol muscle wire, and putting it through five rounds of simulation and review before anything gets printed or bought. Each round asks one question, answers it with a small model, and changes the design. The models are crude, and I say where. But they caught three problems in the v0.1 draft that would each have cost a frustrating evening at the bench.

Everything here regenerates from [`sim/make_figures.py`](../sim/make_figures.py) in about three minutes. The starting design is [design v0.1](design.md); the end result is folded into [design v0.2](design.md) and [firmware v0.2](../firmware/muscle_finger/muscle_finger.ino).

## The starting point

The v0.1 finger is a three-joint 3D-printed finger with one tendon on the palm side. The tendon is pulled by two strands of 0.008 inch (0.203 mm) Flexinol, a commercial nitinol shape memory alloy (SMA) wire that shrinks by a few percent when heated past its transformation temperature. Each strand is 300 mm long, folded around a bearing in the forearm. An elastic band on the back straightens the finger when the wire cools. An ESP32 switches 5 V across the wire through a MOSFET (metal oxide semiconductor field-effect transistor) driver board using PWM (pulse-width modulation).

The v0.1 firmware gave the wire a 1.2 s full-power pulse, then dropped to 35% duty to "hold". Both numbers were guesses.

## Round 1: can we trust a model of a hot wire?

**Question.** Before using a model to judge the design, does it reproduce the one thing we know for sure, the manufacturer's datasheet?

**Model.** One temperature for the whole wire (fine at 0.2 mm: heat spreads across it far faster than it leaves). Joule heating in; natural convection (the [Churchill & Chu 1975](https://doi.org/10.1016/0017-9310(75)90222-7) correlation for a horizontal cylinder) and radiation out; plus the latent heat the wire absorbs as it transforms from its soft martensite phase to its contracted austenite phase, with a simple hysteresis loop between the heating and cooling transformation temperatures. Material constants come from the [Johnson Matthey nitinol properties page](https://matthey.com/products-and-services/medical-components/resource-library/nitinol-technical-properties); wire resistance, currents and relax times from the [Dynalloy Flexinol data](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf) and a [second Flexinol table](https://static.rapidonline.com/pdf/87-6118.pdf). The code is [`sim/sma.py`](../sim/sma.py).

**What we found.** From first principles alone, the model relaxed 1.4 to 2.3 times slower than the datasheet. Real wires shed heat faster than a textbook still-air cylinder (the datasheet tested them vertically, and there's always some air movement). So I fitted it, and hit a wall: **no single believable parameter set matches both the contraction times and the relax times.** I ended up with two models and kept both for the rest of the project:

- **Model P ("physical")**: textbook-style transformation temperatures for "90 °C" wire (all four assumed: martensite finish Mf 55, martensite start Ms 70, austenite start As 80, austenite finish Af 95 °C), with convection scaled up 1.45 times to match relax times. It contracts slower than the datasheet says (about 1.6 to 1.9 s instead of about 1 s).
- **Model F ("fitted")**: four parameters fitted to both columns. It matches the datasheet within about 10%, but only with transformation temperatures (Af about 61 °C) far below what "90 °C wire" implies, so I don't trust its absolute temperatures.

![Model vs datasheet](../figures/fig1_model_vs_datasheet.png)

*Figure 1. Both models against the second Flexinol table. The grey band marks our 0.203 mm wire. The model P spike at 0.10 mm is that row's datasheet current (200 mA), which the model says is too little to finish contracting; I suspect the row, not the physics, but can't tell.*

The rule from here on: **a conclusion only counts if it holds under both models.** The bench test in round 5's list is what eventually picks between them.

Then the first useful result. Put 5 V straight across one strand with no controller (figure 2). It reaches full contraction in 1.8 s (model F) or 3.6 s (model P), and if left on settles at **108 to 124 °C**. That's hot enough to soften printed PETG (polyethylene terephthalate glycol), which typically softens around 80 °C (a general figure, not checked for any particular filament), so the wire has to live in PTFE (polytetrafluoroethylene) tube wherever it is near plastic. It also means a full contraction at 5 V takes longer than v0.1's 1.2 s pulse under either model.

![Uncontrolled heating](../figures/fig2_uncontrolled_heating.png)

*Figure 2. One 300 mm strand on 5 V with nothing switching it off. Dotted lines: each model's Af, above which the wire is fully contracted.*

**Changed.** Two-model approach adopted; PTFE tube moved from "where it touches plastic" to "everywhere near plastic".

## Round 2: how far does the finger curl, and how hard can it press?

**Question.** v0.1 claimed about 150° of curl. Does that survive contact with the datasheet's fine print?

**Model.** Nitinol only recovers the strain that something stretched into it while cold. The Flexinol data gives about 3% recoverable strain at 34.5 MPa of cold "bias" stress, 4% at 69 MPa and nearly 5% at 103 MPa. The bias comes from the return band. Friction is a capstan effect: the tendon bends around each joint, and the force lost grows exponentially with the total wrap angle. Code: [`sim/models.py`](../sim/models.py), [`sim/round2.py`](../sim/round2.py).

**What we found.** v0.1's guessed 1.5 N return band puts only 23 MPa on the two strands. That stretches the cold wire by about 2%, so the finger curls about **87°, not 150°.** The design doc had assumed 3.5% strain without checking what it takes to get it.

Raising the preload helps until friction bites (figure 3). At 3.5 N the bias is 54 MPa, strain about 3.6% and curl about 153°. The catch is friction: in a rough printed channel the wire has to pull 158 MPa to reach full curl, past the 138 MPa that the [second Flexinol table](https://static.rapidonline.com/pdf/87-6118.pdf) gives for the best cycle life, and fingertip force at 90° drops to 0.15 N. In a PTFE-lined channel the same finger needs 81 MPa and presses with about 0.33 N.

![Preload vs curl and grip](../figures/fig3_preload_vs_curl.png)

*Figure 3. Left: free curl against return-band preload for three channel finishes. Right: fingertip force when an object stops the finger at 90°. Friction coefficients are assumptions spanning PTFE to rough PETG. The fingertip force refers everything to one 75 mm lever, a simplification of three joints.*

**Changed.** Return-band preload 1.5 N → 3.5 N. PTFE liner in the tendon channels (not only on the wire). Fingertip force lands at about 0.33 N, short of the 0.5 N target; round 4 looks at that.

## Round 3: does the v0.1 firmware actually work?

**Question.** Run the v0.1 control logic, line for line, against the wire model.

**What we found.** It doesn't work under either model (figure 4, red). The 1.2 s pulse heats the wire to about 69 °C (model P), still below As, so the finger never moves. Under model F it gets 36% of the stroke. And 35% duty holds the wire well below where it would need to be anyway: holding a contracted wire at 5 V takes roughly 57% duty in model P.

The obvious patch is a longer pulse and a higher hold. I tried 3.8 s and 60%, which works on a cold wire. But a fixed pulse doesn't know whether the wire is already warm. On repeated grabs it overshoots to 108 °C and holds the wire hot enough that 10 to 17% of the stroke is still pulled in when the next grab starts (figure 5, red). The v0.1 heat-budget safety cut-off would also have stopped that longer pulse partway.

**The v0.2 idea.** Give the ESP32 a running estimate of the wire temperature: the same heat balance as the simulation, simplified to a few lines of arithmetic it updates every 5 ms (an "observer"). It tracks the estimated phase too, so latent heat is only counted when the wire can actually transform. Then:

- **Boost:** full power until the estimate reaches Af + 10 °C (105 °C).
- **Hold:** regulate the estimate at Ms + 18 °C (88 °C): hot enough to stay contracted, cool enough to let go quickly.
- **Safety:** cut power if the estimate passes 120 °C; full power never longer than 10 s; everything off after 60 s.

The observer is deliberately built on model P, the hotter, slower one. Built on model F, it would end the boost too early on a model-P wire. Built on P, it still works on an F wire, just with more margin than needed.

![Firmware v0.1 vs v0.2](../figures/fig4_firmware_v1_vs_v2.png)

*Figure 4. Flex at 0.5 s, hold, relax at 10.5 s. v0.2 contracts in 3.6 s (model P) or 1.8 s (model F) and holds at about 86 or 77 °C.*

![Repeated grabs](../figures/fig5_repeated_grabs.png)

*Figure 5. Four grabs in a row. v0.2's estimate (dotted) tracks the model wire within a few degrees, so a re-grab from warm gets a shorter boost. Peak 102 °C against 108 °C, and the finger opens fully between grabs.*

I then rewrote the firmware with this controller ([v0.2](../firmware/muscle_finger/muscle_finger.ino)) and checked it by compiling it on a PC against a small mock of the Arduino functions. Its temperature estimate matches the Python version within 0.25 °C over a flex, hold and relax. It still hasn't been compiled against the real Arduino-ESP32 core or run on hardware.

**Changed.** Firmware v0.1 → v0.2 with the temperature observer. A telemetry command streams the estimate for bench calibration.

## Round 4: right wire, right count, right voltage?

**Question.** Is two strands of 0.008 in at 5 V actually the right choice?

**Model.** All combinations of three wire sizes (0.006, 0.008 and 0.010 in), two to four strands, and 5 V or 7.4 V (a two-cell lithium polymer battery), each with the round-2 preload rule (55 MPa) and PTFE-lined channels. Code: [`sim/round4.py`](../sim/round4.py).

**What we found** (figure 6):

- **Thin wire at 5 V is a trap.** 0.006 in wire lets go fastest (about 2 s), but at 5 V a 300 mm strand barely gets hot enough: 2 to 14 s to contract depending on the model.
- **Release time depends only on thickness**: about 2, 3 and 4.5 s for 0.006, 0.008 and 0.010 in. Nothing in the electronics changes that; only moving air or a thinner wire does.
- **7.4 V makes every option fast** (about 1 s), but a driver stuck on would then cook the wire well past 160 °C. At 5 V a stuck-on wire settles at 108 to 124 °C, which is uncomfortable but survivable inside PTFE tube.
- **A third strand gets the 0.5 N fingertip target**, but three strands draw 1.6 A at 5 V, past the 1.5 A rating of the MOSFET board in the [parts list](parts-list.md). That needs a second driver board, which the parts list already includes as a spare.

![Design sweep](../figures/fig6_design_sweep.png)

*Figure 6. Left: fingertip force against grab speed. Hollow markers exceed 3 A total. Right: release time by wire thickness.*

**Changed.** Kept 2 × 0.008 in at 5 V as the default: it fits one driver, and stuck-on stays survivable. Third strand on the second driver is the documented upgrade for more grip.

## Round 5: what happens when the real world disagrees with the model?

**Question.** The controller runs on assumptions: still air, a 25 °C room, wire temperatures from a guess. How badly does it do when those are wrong?

**Model.** 300 simulated builds, each drawn at random: model P or F; airflow from 60% to 140% of nominal; room 10 to 35 °C; all transformation temperatures shifted ±5 °C; wire resistance ±8% (the two datasheets differ by that much); supply ±5%. "Worked" means the finger reached 90% of full curl and stayed above 85% through the hold. Code: [`sim/round5.py`](../sim/round5.py).

**What we found** (figure 7). This round changed my mind about the controller.

| Controller | Worked | Median time to curl | Peak above 110 °C |
|---|---|---|---|
| v0.1 with a longer pulse, 5 V | 83% | 2.1 s | 25% of builds |
| v0.2, temperature estimate only, 5 V | 86% | 2.1 s | 32% of builds |
| v0.2 + knuckle sensor, 5 V | 93% | 2.3 s | 6% of builds |
| v0.2 + knuckle sensor, 6 V | 97% | 1.4 s | 6% of builds |

The estimate-only controller is barely better than the patched v0.1, and runs hotter in the worst cases (up to 148 °C). Its failures are what you'd expect from an estimate with no feedback: in a cold, drafty room the real wire is cooler than the estimate, so the boost stops early; in a warm, still room it's hotter. **The fix isn't a better model, it's a sensor.** With a knuckle angle sensor (a potentiometer or an AS5600 magnetic sensor, both already in the parts list as optional), the firmware ends the boost the moment the finger is actually curled, and nudges the hold up if the finger starts to sag. That moves success to 93% and cuts overheating by more than four times.

Most of the remaining 5 V failures turned out not to be control failures at all. In those builds, a model-P wire in a cold or drafty room can't get past Af at 5 V in under about 6 seconds, if ever. At 6 V every one of them would contract within 3.6 s, and the sensor version succeeds in 97% of builds with a median curl of 1.4 s. The price: stuck-on temperature rises to 139 to 161 °C, so 6 V should come only after the bench test shows it's needed.

![Robustness](../figures/fig7_robustness.png)

*Figure 7. Each dot is one simulated build. Crosses failed to curl or hold. The dashed line is 110 °C.*

**Changed.** The knuckle sensor moves from optional to recommended, and firmware v0.2 uses it when `USE_POT` is set to 1. 6 V is the documented fallback if the bench shows slow contraction.

## Where this leaves the design

| | v0.1 | v0.2 |
|---|---|---|
| Wire | 2 × 0.008 in, 300 mm | same |
| Return band preload | 1.5 N (guess) | 3.5 N |
| Tendon channels | printed | PTFE-lined |
| Expected curl | 150° (claimed) | about 150° (if strain matches the datasheet) |
| Fingertip force | 0.44 N (claimed) | about 0.33 N; 0.5 N with a third strand on a second driver |
| Grab | 1.2 s pulse (doesn't contract in simulation) | 1.8 to 3.6 s, controller decides |
| Let go | 2.2 s (datasheet) | about 3 s from the hold temperature |
| Knuckle sensor | optional | recommended |
| Firmware | fixed pulse | temperature observer + sensor |

## What the simulations can't tell us

- **Which model is right.** The first bench test decides: hang 180 g (55 MPa) from one 300 mm strand, run `f` with telemetry on (`t`), and time the contraction and the relax. Fast (under 2 s) means model F-like; slow means model P-like. Then set `loss_scale` in the firmware so the estimate's timing matches.
- **The real recoverable strain under this load.** The same test gives it: measure the stroke. If it's well under 3.5%, either raise the preload or lengthen the wire.
- **Friction.** Measured by pulling the tendon through the printed finger with a luggage scale, before and after the PTFE liner.
- **Cycle life.** The models say nothing about it. The design keeps cyclic stress under the datasheet's 138 MPa guideline, which is the best I can do on paper.

Things I'd like to try next, in order: the bench test above; a resistance-sensing version (nitinol's resistance changes as it transforms, which could replace the knuckle sensor); and the TCP (twisted-coiled polymer) muscle comparison planned in [design.md](design.md).

## Reproduce it

```
pip install numpy matplotlib
python3 sim/make_figures.py
```

Numbers behind every figure land in `sim/out/`. Sources for all constants are in [references.md](references.md).

---

Kasey Markel & Claude Opus 5.5
