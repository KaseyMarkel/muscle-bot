#!/usr/bin/env python3
"""Back-of-envelope sizing for a nitinol (shape memory alloy) muscle-wire finger.

Wire figures come from Dynalloy's Flexinol technical data sheet:
https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf
Everything else is a design assumption; change the constants and re-run.

Usage: python3 tools/sma_calc.py
"""
import math

# Flexinol data (diameter in inches -> ohms/inch, max pull grams, mA for 1 s contraction, HT off-time s)
FLEXINOL = {
    0.006: (1.3, 330, 400, 1.2),
    0.008: (0.8, 590, 610, 2.2),
    0.010: (0.5, 930, 1000, 3.5),
    0.012: (0.33, 1250, 1750, 6.0),
}

# ---- design assumptions (edit these) ----
DIAMETER_IN = 0.008       # wire diameter
STRANDS = 2               # strands in parallel, each its own loop
LOOP_LENGTH_MM = 300      # active length of each strand (150 mm out + 150 mm back around one idler)
USABLE_STRAIN = 0.035     # design strain; Dynalloy material says contraction is typically a few %, keep it low for long life
IDLER_LOSS = 0.15         # guess: fraction of force lost to idler and tendon friction
SUPPLY_V = 5.0            # supply voltage across each strand
MOMENT_ARM_MM = 4.0       # flexor tendon moment arm at each finger joint
FINGER_LENGTH_MM = 75.0   # knuckle to fingertip
EXTENSOR_PRELOAD_N = 1.5  # guess: return-spring force the flexor must overcome
# -----------------------------------------

ohm_per_in, pull_g, rated_ma, off_s = FLEXINOL[DIAMETER_IN]
length_in = LOOP_LENGTH_MM / 25.4
r_strand = ohm_per_in * length_in
i_strand = SUPPLY_V / r_strand
p_strand = SUPPLY_V * i_strand
force_strand_n = pull_g / 1000 * 9.81
tendon_force = STRANDS * force_strand_n * (1 - IDLER_LOSS)
travel_mm = LOOP_LENGTH_MM * USABLE_STRAIN
total_angle_deg = math.degrees(travel_mm / MOMENT_ARM_MM)
tip_force = max(0.0, (tendon_force - EXTENSOR_PRELOAD_N) * MOMENT_ARM_MM / FINGER_LENGTH_MM)

print(f"Wire: Flexinol {DIAMETER_IN} in, {STRANDS} strand(s) x {LOOP_LENGTH_MM} mm")
print(f"Resistance per strand: {r_strand:.1f} ohm")
print(f"Current per strand at {SUPPLY_V} V: {i_strand*1000:.0f} mA (Dynalloy's 1 s figure: {rated_ma} mA)")
print(f"Total current: {STRANDS*i_strand:.2f} A, heating power {STRANDS*p_strand:.1f} W while fully on")
print(f"Tendon force (after {IDLER_LOSS:.0%} friction guess): {tendon_force:.1f} N")
print(f"Tendon travel at {USABLE_STRAIN:.1%} strain: {travel_mm:.1f} mm")
print(f"Total flexion shared across joints at {MOMENT_ARM_MM} mm moment arm: {total_angle_deg:.0f} deg")
print(f"Rough fingertip force with the finger straight: {tip_force:.2f} N")
print(f"Relax (cool) time from datasheet, HT wire: ~{off_s} s")
