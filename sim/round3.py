"""Round 3: run firmware v0.1's logic on the wire model, then design v0.2."""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from controllers import V1, V1Patched, V2, observer_constants, run
from models import wire
from style import save, C, HERE

def metrics(o, t_cmd=0.5, t_rel=10.5):
    t, xi, T = o["t"], o["xi"], o["T"]
    on = (t >= t_cmd) & (t < t_rel)
    hit = np.where(on & (xi <= 0.05))[0]
    t95 = float(t[hit[0]] - t_cmd) if len(hit) else float("nan")
    after = on & (t > t_cmd + 4)
    held = bool(np.all(xi[after] <= 0.10)) if after.any() else False
    return dict(t_contract=t95, T_peak=float(T.max()), held=held,
                T_hold_mean=float(T[after].mean()), stroke_end=float(1 - xi[on][-1]))

def single(schedule=lambda t: 0.5 <= t < 10.5, t_end=16.0):
    res, runs = {}, {}
    k = observer_constants()
    for plant in ("P", "F"):
        for name, mk in (("v1", V1), ("v2", lambda: V2(k))):
            o = run(mk(), wire(plant), schedule, t_end)
            runs[(plant, name)] = o
            res[f"{plant}_{name}"] = metrics(o)
    return runs, res

def fig_single(runs):
    fig, ax = plt.subplots(2, 2, figsize=(9, 5.4), sharex=True)
    for j, plant in enumerate(("P", "F")):
        w = wire(plant)
        for name, lab in (("v1", "firmware v0.1"), ("v2", "firmware v0.2")):
            o = runs[(plant, name)]
            ax[0, j].plot(o["t"], o["T"], color=C[name], label=lab)
            ax[1, j].plot(o["t"], 1 - o["xi"], color=C[name], label=lab)
        ax[0, j].axhspan(w.Ms, w.Af, color="0.93", zorder=0)
        ax[0, j].text(15.8, w.Ms + 1, "Ms to Af", ha="right", fontsize=7, color="0.45")
        ax[0, j].axvspan(0.5, 10.5, color="#eef4fb", zorder=-1)
        ax[0, j].set(title=f"model {plant}", ylabel="wire temperature (°C)" if j == 0 else None)
        ax[1, j].set(xlabel="time (s)", ylabel="fraction contracted" if j == 0 else None, ylim=(-0.05, 1.05))
    ax[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle("Flex at 0.5 s, hold, relax at 10.5 s (2 × 0.008 in, 300 mm, 5 V)", fontsize=9)
    save(fig, "fig4_firmware_v1_vs_v2")

def repeated():
    # four grabs: 5 s flexed, 3 s released
    sched = lambda t: (t % 8.0) < 5.0 and t < 32.0
    k = observer_constants()
    runs = {}
    for name, mk in (("v1p", V1Patched), ("v2", lambda: V2(k))):
        runs[name] = run(mk(), wire("P"), sched, 34.0)
    fig, ax = plt.subplots(2, 1, figsize=(9, 4.6), sharex=True)
    for name, lab, col in (("v1p", "v0.1 with a longer pulse (3.8 s) and 60% hold", C["v1"]),
                           ("v2", "firmware v0.2", C["v2"])):
        ax[0].plot(runs[name]["t"], runs[name]["T"], color=col, label=lab)
        ax[1].plot(runs[name]["t"], 1 - runs[name]["xi"], color=col)
    ax[0].plot(runs["v2"]["t"], runs["v2"]["That"], color=C["v2"], ls=":", lw=1, label="v0.2's own estimate")
    for g in range(4):
        ax[0].axvspan(8 * g, 8 * g + 5, color="#eef4fb", zorder=-1)
    ax[0].set(ylabel="wire temperature (°C)", title="Four grabs in a row (model P): 5 s flexed, 3 s released")
    ax[1].set(xlabel="time (s)", ylabel="fraction contracted")
    ax[0].legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, "fig5_repeated_grabs")
    out = {}
    for n, r in runs.items():
        t, xi = r["t"], r["xi"]
        rel = [float(1 - xi[(t > 8 * g + 7.9) & (t < 8 * g + 8.0)].mean()) for g in range(3)]
        out[n] = dict(T_peak=float(r["T"].max()), stroke_left_before_next_grab=rel)
    return out

if __name__ == "__main__":
    runs, res = single()
    fig_single(runs)
    res["repeated"] = repeated()
    res["observer"] = observer_constants().__dict__
    json.dump(res, open(os.path.join(HERE, "out", "round3.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
