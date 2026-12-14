"""The two calibrated wire models used in the write-up, plus finger mechanics.

Round 1 found that no single physically comfortable parameter set matches the
Flexinol datasheet on both contraction time and relax time, so every later
result is computed with both and reported as a range:

  P ("physical"): textbook-style transformation temperatures for 90 C wire
     (Mf 55, Ms 70, As 80, Af 95 C, all assumed) with convection scaled x1.45
     to match the datasheet relax times. Contracts slower than the datasheet's
     "1 s at rated current" (about 1.6 to 1.9 s).
  F ("fitted"): four parameters fitted to both contraction and relax times
     (convection x1.79; Mf 45.2, Ms 50.5, As 55.5, Af 60.9 C). Matches the
     datasheet within about 10%, but the temperatures are lower and the
     hysteresis narrower than I'd expect for "90 C" wire, so I don't trust its
     absolute temperatures.
"""
from dataclasses import replace
import math

import numpy as np

from sma import Wire, memory_strain

P_PARAMS = dict(h_scale=1.45, Mf=55.0, Ms=70.0, As=80.0, Af=95.0)
F_PARAMS = dict(h_scale=1.79, Mf=45.15, Ms=50.49, As=55.53, Af=60.86)

# Flexinol sizes we can buy: inch -> (diameter m, Dynalloy ohm per m, Dynalloy pull force g)
DIAMETERS = {0.006: (0.152e-3, 1.3 / 0.0254, 330), 0.008: (0.203e-3, 0.8 / 0.0254, 590),
             0.010: (0.254e-3, 0.5 / 0.0254, 930), 0.012: (0.305e-3, 0.33 / 0.0254, 1250)}


def wire(model, diam_in=0.008, length=0.30, ohm_per_m=None):
    d, r, _ = DIAMETERS[diam_in]
    params = P_PARAMS if model == "P" else F_PARAMS
    return Wire(d=d, length=length, ohm_per_m=ohm_per_m or r, **params)


# ---------------- finger mechanics (round 2) ----------------
SIGMA_MAX = 172e6       # Pa: pull-force tables are rated at 172 MPa (25,000 psi)
E_AUSTENITE = 83e9      # Pa (Johnson Matthey)


def sinew_bundle_area(n_strands, d):
    """Total cross-section (m^2) of n parallel round strands of diameter d (m)."""
    return n_strands * math.pi * d ** 2 / 4


def finger_equilibrium(n_strands, diam_in, length, F0, k_ret, mu, r=4e-3,
                       tip_lever=0.075, sigma_max=SIGMA_MAX, grip_deg=90.0):
    """Static curl of a one-tendon finger.

    F0     return (extensor) force with the finger straight, N
    k_ret  extra return force per mm of tendon travel, N/m
    mu     friction coefficient of the tendon in its channels (capstan model:
           the tendon wraps each joint by that joint's angle, so the total wrap
           equals the total curl angle x/r)
    Returns dict with bias stress, memory strain, travel x, free curl (deg), the
    wire stress at full curl, and a rough fingertip force when an object stops
    the finger at grip_deg of total curl (wire at its rated 172 MPa; the force
    is referred to a single 75 mm lever, a simplification of three joints).
    """
    d = DIAMETERS[diam_in][0]
    A = sinew_bundle_area(n_strands, d)
    sigma_bias = F0 / A                         # straight finger: no wrap, no friction
    eps = memory_strain(sigma_bias / 1e6)
    x_kin = length * eps     # table strains are already measured under load

    def wire_force_needed(x):
        return (F0 + k_ret * x) * math.exp(mu * x / r)

    F_avail = sigma_max * A
    if wire_force_needed(x_kin) <= F_avail:
        x = x_kin
        limited = "strain"
    else:                                       # force-limited: bisection
        lo, hi = 0.0, x_kin
        for _ in range(60):
            mid = (lo + hi) / 2
            if wire_force_needed(mid) <= F_avail:
                lo = mid
            else:
                hi = mid
        x = lo
        limited = "force"
    xg = r * math.radians(grip_deg)            # tendon travel when an object stops the curl
    if xg < x:
        grip = max(F_avail * math.exp(-mu * xg / r) - (F0 + k_ret * xg), 0.0) * r / tip_lever
    else:
        grip = 0.0                              # never reaches the object
    return dict(sigma_bias_mpa=sigma_bias / 1e6, eps=eps, x_mm=x * 1e3,
                curl_deg=math.degrees(x / r), grip_N=grip, limited=limited,
                sigma_curl_mpa=wire_force_needed(x) / A / 1e6)
