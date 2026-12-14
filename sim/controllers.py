"""Python copies of the firmware's control logic, run against the wire model.

V1 mirrors firmware v0.1 exactly (fixed 1.2 s full-power pulse, then 35% duty,
heat-budget lockout, 20 s limit). V2 mirrors firmware v0.2: an on-board
temperature estimate (observer) decides when the wire is hot enough and how
much power holds it there. Both are fed the commanded state each tick and
return a PWM duty from 0 to 1.
"""
import math
from dataclasses import dataclass

from sma import h_natural, SIGMA_SB
from models import wire as make_wire


class V1:
    FLEX_S, HOLD_DUTY, COOL_TAU, LIMIT, RESUME, MAX_ON = 1.2, 0.35, 2.2, 1.6, 0.8, 20.0


    def __init__(self):
        self.heat, self.lock, self.mode, self.t_mode, self.on_for, self.applied = 0, False, "relaxed", 0, 0, 0

    def tick(self, cmd_flex, dt):
        if cmd_flex and self.mode == "relaxed":
            self.mode, self.t_mode = "flexing", 0.0
        if not cmd_flex:
            self.mode = "relaxed"
        self.t_mode += dt
        want = 0.0
        if self.mode == "flexing":
            want = 1.0
            if self.t_mode >= self.FLEX_S:
                self.mode = "holding"
        elif self.mode == "holding":
            want = self.HOLD_DUTY
        self.heat = max(self.heat + (self.applied - self.heat / self.COOL_TAU) * dt, 0.0)
        if self.heat > self.LIMIT:
            self.lock = True
        if self.lock and self.heat < self.RESUME:
            self.lock = False
        if self.lock:
            want = 0.0
        self.on_for = self.on_for + dt if self.mode != "relaxed" else 0.0
        if self.on_for > self.MAX_ON:
            self.mode, want = "relaxed", 0.0
        self.applied = want
        return want


class V1Patched(V1):
    """The obvious patch: a pulse long enough to contract a cold wire on model P,
    a hold duty that keeps it contracted, and a looser heat limit so the longer
    pulse isn't cut off."""
    FLEX_S, HOLD_DUTY, LIMIT = 3.8, 0.60, 2.15


@dataclass
class ObserverConstants:
    """Everything firmware v0.2 needs to know about its wire, per strand."""
    R: float          # ohm
    V: float          # supply volts
    mc: float         # J/K, sensible heat capacity
    mL: float         # J, latent heat of the whole strand
    G0: float         # W/K, heat loss conductance near ambient
    G1: float         # W/K^2, its rise with temperature
    As: float
    Af: float
    Ms: float
    Mf: float
    T_amb: float = 25.0      # assumed; the board has no air sensor
    T_boost: float = 105.0   # end full power here (Af + 10)
    T_hold: float = 88.0     # regulate here while holding (well above Ms)
    T_max: float = 120.0     # estimate above this cuts power
    boost_max_s: float = 10.0


def observer_constants(diam_in=0.008, length=0.30, V=5.0, assume="P"):
    """Constants are taken from the hotter, slower model P on purpose: Round 3
    shows a controller tuned on P still works on F, but not the other way round."""
    w = make_wire(assume, diam_in, length)
    Ta = 25.0
    Ts = [Ta + k for k in range(10, 120, 5)]
    G = [(h_natural(w.d, T, Ta) * w.h_scale * w.area_surf * (T - Ta)
          + w.emissivity * SIGMA_SB * w.area_surf * ((T + 273.15) ** 4 - (Ta + 273.15) ** 4)) / (T - Ta)
         for T in Ts]
    n = len(Ts); xs = [T - Ta for T in Ts]
    mx, my = sum(xs) / n, sum(G) / n
    G1 = sum((x - mx) * (g - my) for x, g in zip(xs, G)) / sum((x - mx) ** 2 for x in xs)
    G0 = my - G1 * mx
    return ObserverConstants(R=w.resistance, V=V, mc=w.mass * w.cp, mL=w.mass * w.latent,
                             G0=G0, G1=G1, As=w.As, Af=w.Af, Ms=w.Ms, Mf=w.Mf,
                             T_boost=w.Af + 10, T_hold=w.Ms + 18)


class V2:
    KP = 0.05            # extra duty per degree below the hold temperature
    MAX_ON = 60.0        # hard stop (s); v0.2 can hold longer because it holds cooler
    T_CAP = 140.0        # with the knuckle sensor: the estimate may run this high
    BUMP_MAX = 45.0      # most the knuckle sensor may raise the hold target (C)
    POS_DONE = 0.95      # knuckle reading (fraction of full curl) that ends the boost
    POS_GAIN = 40.0      # hold: degrees added to the hold target per unit of lost curl, per second

    def __init__(self, k: ObserverConstants, use_position=False):
        self.k = k
        self.use_position = use_position
        self.bump = 0.0           # extra hold temperature learned from the knuckle sensor
        self.T = k.T_amb          # estimated wire temperature
        self.xi = 1.0             # estimated martensite fraction (1 = relaxed)
        self.heating = True
        self.mode, self.t_mode, self.on_for, self.applied = "relaxed", 0.0, 0.0, 0.0

    def loss(self, T):
        dT = T - self.k.T_amb
        return (self.k.G0 + self.k.G1 * dT) * dT

    def observe(self, duty, dt):
        k = self.k
        P = duty * k.V ** 2 / k.R
        dTdt = (P - self.loss(self.T))
        c = k.mc
        # Latent heat, spread evenly across the transformation, but only while the
        # estimated phase can still change (a wire that never cooled below Ms has
        # nothing left to transform when it is reheated).
        if dTdt > 0 and k.As < self.T < k.Af and self.xi > 0:
            c += k.mL / (k.Af - k.As)
        elif dTdt < 0 and k.Mf < self.T < k.Ms and self.xi < 1:
            c += k.mL / (k.Ms - k.Mf)
        self.T += dTdt / c * dt
        if dTdt > 0:
            self.xi = min(self.xi, min(max((k.Af - self.T) / (k.Af - k.As), 0.0), 1.0))
        else:
            self.xi = max(self.xi, min(max((k.Ms - self.T) / (k.Ms - k.Mf), 0.0), 1.0))

    def tick(self, cmd_flex, dt, pos=None):
        k = self.k
        if cmd_flex and self.mode == "relaxed":
            self.mode, self.t_mode, self.bump = "boost", 0.0, 0.0
        if not cmd_flex:
            self.mode = "relaxed"
        self.t_mode += dt
        want = 0.0
        if self.mode == "boost":
            want = 1.0
            if self.use_position:
                done = pos >= self.POS_DONE or self.T >= self.T_CAP
            else:
                done = self.T >= k.T_boost
            if done or self.t_mode > k.boost_max_s:
                self.mode = "hold"
        if self.mode == "hold":
            if self.use_position:      # slowly raise the hold target if the finger sags
                self.bump = min(max(self.bump + self.POS_GAIN * (self.POS_DONE - 0.05 - pos) * dt, 0.0), self.BUMP_MAX)
            target = k.T_hold + self.bump
            ff = self.loss(target) * k.R / k.V ** 2
            want = min(max(ff + self.KP * (target - self.T), 0.0), 1.0)
        if self.T > (self.T_CAP if self.use_position else k.T_max):
            want = 0.0
        self.on_for = self.on_for + dt if self.mode != "relaxed" else 0.0
        if self.on_for > self.MAX_ON:
            self.mode, want = "relaxed", 0.0
        self.observe(want, dt)
        self.applied = want
        return want


def run(ctrl, w, schedule, t_end, dt=2e-3, T_amb=22.0, h_mult=1.0, V=5.0, pos_noise=0.02, seed=0):
    """schedule(t) -> True while flex is commanded. Duty becomes an RMS current.
    A controller with use_position gets the knuckle reading (stroke fraction plus
    2% noise, standing in for a pot or hall sensor)."""
    from sma import State, step
    import numpy as np
    rng = np.random.default_rng(seed)
    n = int(round(t_end / dt))
    I_full = V / w.resistance
    s = State(T_amb, 1.0)
    out = {k: np.empty(n) for k in ("t", "T", "xi", "duty", "That")}
    for i in range(n):
        t = i * dt
        if isinstance(ctrl, V2) and ctrl.use_position:
            d = ctrl.tick(schedule(t), dt, pos=(1 - s.xi) + pos_noise * rng.standard_normal())
        else:
            d = ctrl.tick(schedule(t), dt)
        out["t"][i], out["T"][i], out["xi"][i], out["duty"][i] = t, s.T, s.xi, d
        out["That"][i] = getattr(ctrl, "T", float("nan"))
        s, _ = step(w, s, I_full * math.sqrt(d), dt, T_amb, h_mult)
    return out
