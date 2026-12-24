"""EXP-010: STEPS nokta olasılığı + RainNet karması (lead bazında), gün-dışarıda çapraz doğrulama.

Girdi: experiments/results/exp010_samples.npz (modal_app.py::blend)
Çıktı: experiments/results/exp010.json
Kullanım (engine/ içinden): uv run python ../experiments/exp010_blend_fit.py
"""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

R = Path(__file__).resolve().parent / "results"
d = dict(np.load(R / "exp010_samples.npz"))
day = np.array([t[:10] for t in d["case_t0"]])[d["case"]]
DAYS = sorted(set(day))
y = d["y"].astype(float)                         # (n, 6)
NL = y.shape[1]
LEAD_MIN = [round(9.33 * (k + 1)) for k in range(NL)]
VARS = ["rn1", "rn1c", "rn2", "rn2c"]
eps = 1e-4
lg = lambda p: np.log(np.clip(p, eps, 1 - eps) / (1 - np.clip(p, eps, 1 - eps)))
sig = lambda z: 1 / (1 + np.exp(-z))


def feats(k, v):
    return np.stack([lg(d["p_st"][:, k]), d[v + "_f"][:, k], np.log(d[v + "_m"][:, k] + 0.01)], 1)


def fit_logit(X, t):
    Xb = np.c_[np.ones(len(X)), X]
    f = lambda w: (np.logaddexp(0, Xb @ w) - t * (Xb @ w)).mean() + 1e-4 * (w[1:] ** 2).sum()
    g = lambda w: Xb.T @ (sig(Xb @ w) - t) / len(t) + 2e-4 * np.r_[0, w[1:]]
    return minimize(f, np.r_[0, 1, np.zeros(X.shape[1] - 1)], jac=g, method="L-BFGS-B").x


def cv(predict_fit):
    """predict_fit(train_mask, test_mask, k) → test olasılıkları. Dönüş: (n, NL) CV tahmini."""
    P = np.zeros_like(y)
    for dd in DAYS:
        te, tr = day == dd, day != dd
        for k in range(NL):
            P[te, k] = predict_fit(tr, te, k)
    return P


models = {
    "steps": lambda tr, te, k: d["p_st"][te, k],
    "extrap": lambda tr, te, k: d["p_ext"][te, k],
}
for v in VARS:
    models[f"{v} yalnız"] = lambda tr, te, k, v=v: d[v + "_f"][te, k]

    def lin(tr, te, k, v=v, store={}):
        ws = np.linspace(0, 1, 21)
        b = [((w * d[v + "_f"][tr, k] + (1 - w) * d["p_st"][tr, k] - y[tr, k]) ** 2).mean() for w in ws]
        w = ws[int(np.argmin(b))]
        store.setdefault(k, []).append(round(float(w), 2))
        return w * d[v + "_f"][te, k] + (1 - w) * d["p_st"][te, k]
    lin.w = lin.__defaults__[-1]
    models[f"steps+{v} doğrusal"] = lin

    def stack(tr, te, k, v=v):
        X = feats(k, v)
        w = fit_logit(X[tr], y[tr, k])
        return sig(np.c_[np.ones(te.sum()), X[te]] @ w)
    models[f"steps+{v} lojistik"] = stack


def platt(tr, te, k):
    X = feats(k, "rn1")[:, :1]
    w = fit_logit(X[tr], y[tr, k])
    return sig(np.c_[np.ones(te.sum()), X[te]] @ w)
models["steps Platt (kontrol)"] = platt

clim = y.mean(0)
bs_clim = ((clim - y) ** 2).mean(0)
dry = (~d["now_wet"].astype(bool)) & (d["dist"] > 2)
o_on = np.where(y[dry].any(1), y[dry].argmax(1), -1)


def onset(P, thr):
    f = np.where((P[dry] >= thr).any(1), (P[dry] >= thr).argmax(1), -1)
    h = ((o_on >= 0) & (f >= 0)).sum(); m = ((o_on >= 0) & (f < 0)).sum(); fa = ((o_on < 0) & (f >= 0)).sum()
    early = ((o_on >= 0) & (f >= 0) & (o_on <= 1)).sum(); n_early = (o_on >= 0) & (o_on <= 1)
    return {"pod": round(h / max(h + m, 1), 3), "far": round(fa / max(h + fa, 1), 3), "csi": round(h / max(h + m + fa, 1), 3),
            "pod_ilk2": round(early / max(n_early.sum(), 1), 3)}


out = {"n_points": int(len(y)), "n_cases": int(len(d["case_t0"])), "days": DAYS, "base_rate": clim.round(4).tolist(),
       "lead_min": LEAD_MIN, "n_dry_onset_pts": int(dry.sum()), "n_onsets": int((o_on >= 0).sum()), "models": {}}
for name, fn in models.items():
    P = cv(fn)
    bs = ((P - y) ** 2).mean(0)
    rel = []
    for lo in np.arange(0, 1, 0.1):
        m = (P[:, 0] >= lo) & (P[:, 0] < lo + 0.1)
        rel.append([round(lo + 0.05, 2), int(m.sum()), round(float(y[m, 0].mean()), 3) if m.sum() else None])
    out["models"][name] = {"brier": bs.round(5).tolist(), "bss": (1 - bs / bs_clim).round(3).tolist(),
                           "onset_p0.5": onset(P, 0.5), "onset_p0.2": onset(P, 0.2), "reliability_lead1": rel}
    if hasattr(fn, "w"):
        out["models"][name]["w_by_lead"] = {LEAD_MIN[k]: v for k, v in fn.w.items()}
# operasyon için: tüm günlerle uydurulmuş lojistik katsayılar (seçilen varyant)
BEST = "rn2c"
out["operational"] = {"variant": BEST, "cal_db": 12.5, "features": ["logit(p_steps)", "frac(rn>=0.1)", "log(mean_rn+0.01)"],
                      "coef_by_lead": [fit_logit(feats(k, BEST), y[:, k]).round(4).tolist() for k in range(NL)]}
(R / "exp010.json").write_text(json.dumps(out, indent=1))

print("n", out["n_points"], "vaka", out["n_cases"], "günler", DAYS, "taban oran", out["base_rate"])
print("| Model | BSS " + " / ".join(map(str, LEAD_MIN)) + " dk | Brier 9 dk | başlangıç P≥0.5 POD/FAR/CSI | P≥0.2 POD/FAR/CSI |")
for name, r in out["models"].items():
    a, b = r["onset_p0.5"], r["onset_p0.2"]
    print(f"| {name} | {' / '.join(f'{x:.3f}' for x in r['bss'])} | {r['brier'][0]:.4f} | {a['pod']}/{a['far']}/{a['csi']} | {b['pod']}/{b['far']}/{b['csi']} |"
          + (f" w={r['w_by_lead']}" if "w_by_lead" in r else ""))
