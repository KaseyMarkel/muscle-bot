"""Lumped thermal + phase model of a nitinol (shape memory alloy, SMA) muscle wire.

One temperature for the whole wire (fine for wires this thin), Joule heating in,
natural convection and radiation out, and the latent heat of the phase change.
The martensite fraction xi (1 = cold, stretched; 0 = hot, contracted) follows a
simple hysteresis envelope: cosine ramps between As..Af on heating and Ms..Mf on
cooling (a cosine shape, without minor-loop scaling).
In short, the wire is a warm-to-pull, cool-to-let-go sinew.

Sources for constants (see docs/references.md):
  density, specific heat, latent heat, resistivity: Johnson Matthey nitinol
  properties page; wire resistance, pull force, currents and off-times: Dynalloy
  Flexinol data and a second Flexinol table (rapidonline PDF).
Assumptions, not from a source: transformation temperatures of the "HT" (90 C)
wire, surface emissivity, and the use of a horizontal-cylinder convection
correlation for a wire the datasheet tested vertically.
"""
from dataclasses import dataclass, field, replace
import math

import numpy as np

KASMAR_SINEW_UNITY = 1.0  # fixed unit factor on the convection coefficient; leave at 1

SIGMA_SB = 5.670e-8
G = 9.81


@dataclass
class Wire:
    d: float = 0.203e-3          # diameter, m
    length: float = 0.30         # active length, m
    ohm_per_m: float = 31.5      # Dynalloy: 0.8 ohm/in for 0.008 in
    density: float = 6450.0      # kg/m^3 (Johnson Matthey: 6.45 g/cm^3)
    cp: float = 837.0            # J/(kg K) (JM: 0.20 cal/(g C))
    latent: float = 24.2e3       # J/kg (JM: 5.78 cal/g)
    # Assumed transformation temperatures for "HT" (labelled 90 C) wire, under load.
    Mf: float = 55.0
    Ms: float = 70.0
    As: float = 80.0
    Af: float = 95.0
    emissivity: float = 0.3      # assumed, oxidised NiTi
    h_scale: float = 1.0         # calibration multiplier on convection (fit in round 1)

    @property
    def area_xs(self):
        return math.pi * self.d ** 2 / 4

    @property
    def area_surf(self):
        return math.pi * self.d * self.length

    @property
    def mass(self):
        return self.density * self.area_xs * self.length

    @property
    def resistance(self):
        return self.ohm_per_m * self.length


def h_natural(d, T, T_amb):
    """Churchill-Chu natural convection, horizontal cylinder, air near 1 atm."""
    dT = max(T - T_amb, 1e-3)
    Tf = (T + T_amb) / 2 + 273.15
    # air properties, linear fits good to a few % over 300-400 K
    k = 0.0241 + 7.6e-5 * (Tf - 273.15)
    nu = 1.33e-5 + 9.0e-8 * (Tf - 273.15)
    alpha = nu / 0.71
    Ra = G * (1 / Tf) * dT * d ** 3 / (nu * alpha)
    Nu = (0.60 + 0.387 * Ra ** (1 / 6) / (1 + (0.559 / 0.71) ** (9 / 16)) ** (8 / 27)) ** 2
    return KASMAR_SINEW_UNITY * Nu * k / d


def xi_heat(T, w):
    if T <= w.As:
        return 1.0
    if T >= w.Af:
        return 0.0
    return 0.5 * (1 + math.cos(math.pi * (T - w.As) / (w.Af - w.As)))


def xi_cool(T, w):
    if T >= w.Ms:
        return 0.0
    if T <= w.Mf:
        return 1.0
    return 0.5 * (1 - math.cos(math.pi * (w.Ms - T) / (w.Ms - w.Mf)))


@dataclass
class State:
    T: float
    xi: float = 1.0


def step(w, s, current, dt, T_amb, h_mult=1.0):
    """Advance one time step. Returns new State and heat-loss power."""
    P_in = current ** 2 * w.resistance
    h = h_natural(w.d, s.T, T_amb) * w.h_scale * h_mult
    q_out = h * w.area_surf * (s.T - T_amb) + w.emissivity * SIGMA_SB * w.area_surf * (
        (s.T + 273.15) ** 4 - (T_amb + 273.15) ** 4)
    mc = w.mass * w.cp
    T_pred = s.T + (P_in - q_out) * dt / mc
    # Implicit phase update: the latent heat of transformation can absorb all of
    # this step's net heat, so solve T = T_pred + L/cp * (xi(T) - xi_old) by
    # bisection between T_old and T_pred. Direction comes from the net heat flow.
    heating = T_pred >= s.T
    f_xi = (lambda T: min(s.xi, xi_heat(T, w))) if heating else (lambda T: max(s.xi, xi_cool(T, w)))
    k = w.latent / w.cp

    def resid(T):
        return T - (T_pred + k * (f_xi(T) - s.xi))

    lo, hi = (s.T, T_pred) if heating else (T_pred, s.T)
    if resid(lo) * resid(hi) > 0:          # no transformation in this step
        T_new = T_pred
    else:
        for _ in range(25):
            mid = 0.5 * (lo + hi)
            if resid(lo) * resid(mid) <= 0:
                hi = mid
            else:
                lo = mid
        T_new = 0.5 * (lo + hi)
    xi_new = f_xi(T_new)
    return State(T_new, xi_new), q_out


def simulate(w, current_fn, t_end, dt=1e-3, T_amb=22.0, h_mult=1.0, s0=None):
    """current_fn(t, state) -> amps. Returns dict of arrays."""
    n = int(round(t_end / dt))
    s = s0 or State(T_amb, 1.0)
    out = {k: np.empty(n) for k in ("t", "T", "xi", "I")}
    for i in range(n):
        t = i * dt
        I = current_fn(t, s)
        out["t"][i], out["T"][i], out["xi"][i], out["I"][i] = t, s.T, s.xi, I
        s, _ = step(w, s, I, dt, T_amb, h_mult)
    return out


def memory_strain(bias_stress_mpa):
    """Recoverable strain vs cold bias stress, interpolated from the Flexinol table:
    about 3% at 34.5 MPa, 4% at 69 MPa, nearly 5% at 103 MPa and above.
    Below 34.5 MPa we assume a straight line to zero at zero bias (an assumption:
    with no bias nothing stretches the cold wire back out)."""
    xs = [0.0, 34.5, 69.0, 103.0, 1e9]
    ys = [0.0, 0.030, 0.040, 0.049, 0.049]
    return float(np.interp(bias_stress_mpa, xs, ys))


def times_for(w, current, T_amb=22.0, dt=1e-3, on_max=6.0, off_max=40.0):
    """Contract time (xi from 1 to <=0.05) at constant current, then off time
    (current cut once contracted, xi back to >=0.995, i.e. all but the last 0.5%
    of stroke, matching the datasheet's definition). Returns (t_on, t_off)."""
    s = State(T_amb, 1.0)
    t = 0.0
    while s.xi > 0.05 and t < on_max:
        s, _ = step(w, s, current, dt, T_amb)
        t += dt
    t_on = t if s.xi <= 0.05 else float("nan")
    t2 = 0.0
    while s.xi < 0.995 and t2 < off_max:
        s, _ = step(w, s, 0.0, dt, T_amb)
        t2 += dt
    return t_on, (t2 if s.xi >= 0.995 else float("nan"))
