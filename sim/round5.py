"""Round 5: does v0.2 still work when the real wire and room differ from the model?"""
import json, os, sys
from dataclasses import replace
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from controllers import V1Patched, V2, observer_constants, run
from models import wire
from style import save, C, HERE

N = int(os.environ.get("MC_N", 300))
T_FLEX, T_REL, T_END = 0.5, 10.5, 12.0

def sample(rng):
    shift = rng.uniform(-5, 5)
    return dict(model=rng.choice(["P", "F"]), h_mult=rng.uniform(0.6, 1.4),
                T_amb=rng.uniform(10, 35), shift=shift, r_mult=rng.uniform(0.92, 1.08),
                V=rng.uniform(4.75, 5.25))

def plant(p):
    w = wire(p["model"])
    s = p["shift"]
    return replace(w, Mf=w.Mf + s, Ms=w.Ms + s, As=w.As + s, Af=w.Af + s,
                   ohm_per_m=w.ohm_per_m * p["r_mult"])

def score(o):
    t, xi, T = o["t"], o["xi"], o["T"]
    on = (t >= T_FLEX) & (t < T_REL)
    hit = np.where(on & (xi <= 0.10))[0]            # 90% of full stroke
    t_c = float(t[hit[0]] - T_FLEX) if len(hit) else float("nan")
    late = on & (t > T_FLEX + 6)
    return dict(t_contract=t_c, T_peak=float(T.max()), held=bool(np.all(xi[late] <= 0.15)),
                stroke_late_min=float(1 - xi[late].max()))

def main():
    rng = np.random.default_rng(14)
    k = observer_constants()
    k6 = observer_constants(V=6.0)
    sched = lambda t: T_FLEX <= t < T_REL
    rows = []
    for i in range(N):
        p = sample(rng)
        w = plant(p)
        r = dict(p)
        for name, mk, vs in (("v1p", V1Patched, 1.0), ("v2", lambda: V2(k), 1.0),
                             ("v2s", lambda: V2(k, use_position=True), 1.0),
                             ("v2s6", lambda: V2(k6, use_position=True), 1.2)):
            o = run(mk(), w, sched, T_END, T_amb=p["T_amb"], h_mult=p["h_mult"], V=p["V"] * vs)
            for kk, vv in score(o).items():
                r[f"{name}_{kk}"] = vv
        rows.append(r)
    return rows

def summarize(rows):
    out = {}
    for n in ("v1p", "v2", "v2s", "v2s6"):
        tc = np.array([r[f"{n}_t_contract"] for r in rows])
        tp = np.array([r[f"{n}_T_peak"] for r in rows])
        held = np.array([r[f"{n}_held"] for r in rows])
        ok = held & ~np.isnan(tc)
        out[n] = dict(success=float(ok.mean()), t_contract_median=float(np.nanmedian(tc)),
                      t_contract_p90=float(np.nanpercentile(tc, 90)),
                      T_peak_median=float(np.median(tp)), T_peak_max=float(tp.max()),
                      frac_over_110=float((tp > 110).mean()))
    return out

def fig(rows):
    fig, axs = plt.subplots(2, 2, figsize=(9.4, 6.4), sharey=True, sharex=True)
    ax = axs.ravel()
    labels = (("v1p", "5 V: v0.1 with a longer pulse"), ("v2", "5 V: v0.2, estimate only"),
              ("v2s", "5 V: v0.2 + knuckle sensor"), ("v2s6", "6 V: v0.2 + knuckle sensor"))
    summ = summarize(rows)
    for a, (n, lab) in zip(ax, labels):
        for r in rows:
            tc = r[f"{n}_t_contract"]
            ok = r[f"{n}_held"] and not np.isnan(tc)
            x = tc if not np.isnan(tc) else 7.6
            a.scatter(x, r[f"{n}_T_peak"], s=10, alpha=0.6,
                      color=(C["P"] if r["model"] == "P" else C["F"]) if ok else C["v1"],
                      marker="o" if ok else "x")
        a.axhline(110, color="0.5", ls="--", lw=1)
        a.axvline(7.2, color="0.85", lw=1)
        a.text(7.6, 147, "never\ncontracted", fontsize=7, ha="center", va="top", color="0.4")
        a.set(title=f"{lab}: {summ[n]['success']:.0%} worked", xlim=(0, 8))
    for a in axs[1]: a.set_xlabel("time to contract (s)")
    for a in axs[:, 0]: a.set_ylabel("peak wire temperature (°C)")
    from matplotlib.lines import Line2D
    ax[3].legend(handles=[Line2D([], [], marker="o", ls="", color=C["P"], label="worked, model P"),
                          Line2D([], [], marker="o", ls="", color=C["F"], label="worked, model F"),
                          Line2D([], [], marker="x", ls="", color=C["v1"], label="failed to contract or hold")],
                 frameon=False, fontsize=7, loc="upper right")
    fig.suptitle(f"{len(rows)} simulated builds: air flow ±40%, room 10 to 35 °C, wire ±5 °C and ±8% resistance, supply ±5%",
                 fontsize=8)
    save(fig, "fig7_robustness")

if __name__ == "__main__":
    if os.environ.get("REPLOT"):        # redraw from the saved run without re-simulating
        rows = json.load(open(os.path.join(HERE, "out", "round5.json")))["rows"]
        fig(rows)
        sys.exit()
    rows = main()
    fig(rows)
    s = summarize(rows)
    json.dump({"summary": s, "rows": rows}, open(os.path.join(HERE, "out", "round5.json"), "w"), indent=1,
              default=lambda x: x.item() if hasattr(x, "item") else str(x))
    print(json.dumps(s, indent=1))
    fails = [r for r in rows if not (r["v2_held"] and not np.isnan(r["v2_t_contract"]))]
    print("v2 failures:", len(fails))
    for r in fails[:15]:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if not k.startswith("v1p")})
    fails = [r for r in rows if not (r["v2s_held"] and not np.isnan(r["v2s_t_contract"]))]
    print("v2s failures:", len(fails))
    for r in fails[:15]:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if not k.startswith("v1p")})
