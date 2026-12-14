"""Round 4: which wire size, how many strands, which supply voltage?"""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sma import State, step
from models import wire, finger_equilibrium, DIAMETERS
from style import save, HERE

BIAS_MPA = 55.0      # preload stress chosen in round 2
LENGTH = 0.30        # sets the tendon travel (about 11 mm at 3.7% strain)
MU = 0.05            # PTFE-lined channels

def contract_relax(w, V, dt=2e-3, T_amb=22.0):
    """Full power until contracted, then a short hold at the temperature v0.2
    holds (Ms + 18 C), then off. Returns (contract s, relax s)."""
    I = V / w.resistance
    s, t = State(T_amb, 1.0), 0.0
    while s.xi > 0.05 and t < 15:
        s, _ = step(w, s, I, dt, T_amb); t += dt
    t_on = t if s.xi <= 0.05 else float("nan")
    # bring it to the hold temperature, then cut power
    s = State(min(s.T, w.Ms + 18) if s.T > w.Ms + 18 else w.Ms + 18, 0.0)
    t2 = 0.0
    while s.xi < 0.95 and t2 < 30:
        s, _ = step(w, s, 0.0, dt, T_amb); t2 += dt
    return t_on, t2

def sweep():
    rows = []
    for diam in (0.006, 0.008, 0.010):
        d = DIAMETERS[diam][0]
        A1 = math.pi * d * d / 4
        for n in (2, 3, 4):
            F0 = BIAS_MPA * 1e6 * A1 * n
            mech = finger_equilibrium(n, diam, LENGTH, F0, 100.0, MU)
            for V in (5.0, 7.4):
                row = dict(diam=diam, n=n, V=V, F0=F0, curl=mech["curl_deg"], grip=mech["grip_N"])
                for m in ("P", "F"):
                    w = wire(m, diam, LENGTH)
                    row[f"I_total"] = n * V / w.resistance
                    row[f"on_{m}"], row[f"off_{m}"] = contract_relax(w, V)
                rows.append(row)
    return rows

def fig(rows):
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, NullFormatter
    fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.9), gridspec_kw=dict(width_ratios=[2.2, 1]))
    marks = {0.006: "o", 0.008: "s", 0.010: "D"}
    for r in rows:
        col = "#2a6fb0" if r["V"] == 5.0 else "#b03a2e"
        face = col if r["I_total"] <= 3.0 else "none"
        lo, hi = sorted([r["on_P"], r["on_F"]])
        x = (lo + hi) / 2
        ax[0].errorbar(x, r["grip"], xerr=[[x - lo], [hi - x]], fmt=marks[r["diam"]], color=col,
                       mfc=face, ms=6, lw=0.8, capsize=2)
        ax[0].annotate(f'{r["n"]}', (x, r["grip"]), xytext=(4, 3), textcoords="offset points", fontsize=7)
    ax[0].set(xlabel="time to contract from cold (s)", ylabel="fingertip force at 90° curl (N)",
              title="Grip versus speed of a grab", xscale="log")
    ax[0].xaxis.set_major_locator(FixedLocator([0.5, 1, 2, 5, 10]))
    ax[0].xaxis.set_minor_formatter(NullFormatter())
    ax[0].set_xticklabels(["0.5", "1", "2", "5", "10"])
    h = [Line2D([], [], marker=m, ls="", color="0.3", label=f"{k:.3f} in wire") for k, m in marks.items()]
    h += [Line2D([], [], marker="o", ls="", color="#2a6fb0", label="5 V"),
          Line2D([], [], marker="o", ls="", color="#b03a2e", label="7.4 V"),
          Line2D([], [], marker="o", ls="", color="0.3", mfc="none", label="over 3 A total")]
    ax[0].legend(handles=h, frameon=False, fontsize=7, loc="upper center", ncol=2)
    ax[0].set_ylim(0.1, 1.45)
    # release time depends on wire diameter only
    seen = {}
    for r in rows:
        seen[r["diam"]] = sorted([r["off_P"], r["off_F"]])
    for i, (d, (lo, hi)) in enumerate(sorted(seen.items())):
        ax[1].bar(i, (lo + hi) / 2, color="0.75", width=0.6)
        ax[1].errorbar(i, (lo + hi) / 2, yerr=[[(hi - lo) / 2], [(hi - lo) / 2]], color="k", capsize=3, lw=0.8)
    ax[1].set_xticks(range(len(seen)), [f"{d:.3f} in" for d in sorted(seen)])
    ax[1].set(ylabel="time to release (s)", title="Letting go: only thickness matters")
    fig.text(0.01, 0.01, "Numbers by points: strand count. Bars span models P and F; markers sit at their mean. "
             "300 mm strands, preload 55 MPa, PTFE-lined tendon.", fontsize=7, color="0.4")
    save(fig, "fig6_design_sweep")

if __name__ == "__main__":
    rows = sweep()
    fig(rows)
    json.dump(rows, open(os.path.join(HERE, "out", "round4.json"), "w"), indent=1)
    for r in rows:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
