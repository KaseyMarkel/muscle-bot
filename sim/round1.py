"""Round 1: does the thermal model reproduce the Flexinol datasheet?"""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sma import Wire, simulate, times_for
from models import P_PARAMS, F_PARAMS, wire
import datasheets
from style import save, C, HERE

def validation():
    rows = [r for r in datasheets.B if 0.07e-3 < r[0] < 0.40e-3]
    out = {"d_mm": [], "ds_off": [], "ds_on": []}
    for name, params in (("P", P_PARAMS), ("F", F_PARAMS)):
        out[name + "_on"], out[name + "_off"] = [], []
        for d, r, f, I, off in rows:
            w = Wire(d=d, length=0.3, ohm_per_m=r, **params)
            ton, toff = times_for(w, I)
            out[name + "_on"].append(ton); out[name + "_off"].append(toff)
    for d, r, f, I, off in rows:
        out["d_mm"].append(d * 1e3); out["ds_off"].append(off); out["ds_on"].append(1.0)
    return out

def fig_validation(v):
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    d = v["d_mm"]
    ax[0].plot(d, v["ds_on"], "k--", label="datasheet (about 1 s)")
    ax[0].plot(d, v["P_on"], "o-", color=C["P"], label="model P (physical)")
    ax[0].plot(d, v["F_on"], "s-", color=C["F"], label="model F (fitted)")
    ax[0].set(xlabel="wire diameter (mm)", ylabel="time to contract (s)",
              title="Contraction at the datasheet current")
    ax[1].plot(d, v["ds_off"], "k--", label="datasheet (90 °C wire)")
    ax[1].plot(d, v["P_off"], "o-", color=C["P"], label="model P")
    ax[1].plot(d, v["F_off"], "s-", color=C["F"], label="model F")
    ax[1].set(xlabel="wire diameter (mm)", ylabel="relax time (s)",
              title="Relax after current is cut")
    ax[0].legend(frameon=False, fontsize=8); ax[1].legend(frameon=False, fontsize=8)
    for a in ax: a.axvline(0.203, color="0.8", lw=6, zorder=0)
    save(fig, "fig1_model_vs_datasheet")

def fig_full_power():
    # one 0.008 in strand, 300 mm, straight across 5 V (no controller)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    res = {}
    for name in ("P", "F"):
        w = wire(name)
        I = 5.0 / w.resistance
        o = simulate(w, lambda t, s: I, 20.0, dt=2e-3)
        ax[0].plot(o["t"], o["T"], color=C[name], label=f"model {name}")
        ax[1].plot(o["t"], 1 - o["xi"], color=C[name], label=f"model {name}")
        res[name] = dict(I=I, T_end=float(o["T"][-1]),
                         t_full=float(o["t"][np.argmax(o["xi"] < 0.05)]))
        w2 = wire(name)
        ax[0].axhline(w2.Af, color=C[name], ls=":", lw=1)
        ax[0].text(19.8, w2.Af + 1.5, f"fully contracted above here (model {name})", ha="right",
                   fontsize=7, color=C[name])
    ax[0].axhline(80, color="0.5", ls="--", lw=1)
    ax[0].text(19.8, 74, "PETG softens around 80 °C: keep the wire in PTFE tube", ha="right",
               fontsize=7, color="0.4")
    ax[0].set(xlabel="time (s)", ylabel="wire temperature (°C)", title="Uncontrolled: 5 V across one strand")
    ax[1].set(xlabel="time (s)", ylabel="fraction contracted", title="Stroke")
    ax[0].legend(frameon=False, fontsize=8)
    ax[1].set_xlim(0, 4)
    save(fig, "fig2_uncontrolled_heating")
    return res

if __name__ == "__main__":
    v = validation()
    fig_validation(v)
    r = fig_full_power()
    json.dump({"validation": v, "full_power": r}, open(os.path.join(HERE, "out", "round1.json"), "w"), indent=1,
              default=float)
    print(json.dumps(r, indent=1)); print({k: np.round(v[k], 2).tolist() for k in v})
