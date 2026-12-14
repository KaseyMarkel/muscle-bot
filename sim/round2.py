"""Round 2: how far does the finger curl, and how hard can it press?"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import finger_equilibrium
from style import save, HERE

MUS = [(0.05, "PTFE-lined channel (μ≈0.05)", "#2e8b57"),
       (0.15, "smooth printed channel (μ≈0.15)", "#d9822b"),
       (0.30, "rough printed channel (μ≈0.3)", "#b03a2e")]
K_RET = 100.0          # N/m: a soft elastic return band
V1_F0, V2_F0 = 1.5, 3.5

def sweep(n=2, diam=0.008, length=0.30):
    F0s = np.linspace(0.5, 8, 61)
    res = {}
    for mu, _, _ in MUS:
        rs = [finger_equilibrium(n, diam, length, F0, K_RET, mu) for F0 in F0s]
        res[mu] = dict(curl=[r["curl_deg"] for r in rs], grip=[r["grip_N"] for r in rs],
                       sigma=[r["sigma_curl_mpa"] for r in rs])
    return F0s, res

def fig(F0s, res):
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    for mu, lab, col in MUS:
        ax[0].plot(F0s, res[mu]["curl"], color=col, label=lab)
        ax[1].plot(F0s, res[mu]["grip"], color=col, label=lab)
    for a in ax:
        a.axvline(V1_F0, color="0.6", ls="--", lw=1)
        a.axvline(V2_F0, color="0.2", ls="-", lw=1)
    ax[0].axhspan(140, 170, color="0.92", zorder=0)
    ax[0].text(0.6, 172, "target curl", fontsize=8, color="0.4")
    ax[0].text(V1_F0 + 0.1, 20, "v0.1\npreload", fontsize=8, color="0.4")
    ax[0].text(V2_F0 + 0.1, 20, "v0.2\npreload", fontsize=8)
    ax[0].set(xlabel="return-band preload, finger straight (N)", ylabel="free curl, all joints (°)",
              title="How far it curls (2 × 0.008 in strands)", ylim=(0, 230))
    ax[1].set(xlabel="return-band preload, finger straight (N)", ylabel="fingertip force at 90° curl (N)",
              title="How hard it presses on an object")
    ax[1].legend(frameon=False, fontsize=8)
    save(fig, "fig3_preload_vs_curl")

if __name__ == "__main__":
    F0s, res = sweep()
    fig(F0s, res)
    pts = {f"{F0}N_mu{mu}": finger_equilibrium(2, 0.008, 0.30, F0, K_RET, mu)
           for F0 in (V1_F0, V2_F0) for mu, _, _ in MUS}
    json.dump(pts, open(os.path.join(HERE, "out", "round2.json"), "w"), indent=1)
    for k, v in pts.items(): print(k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items()})
