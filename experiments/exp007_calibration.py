"""EXP-007 (b): ensemble nokta olasılığının istatistiksel (ML) kalibrasyonu.

Girdi: exp008_point_events.py'nin yazdığı experiments/results/exp007_samples.npz
(STEPS 2 km/20 üye, komşuluk r = 2 + 0.2·τ km; hedef y = 3×3 km ortalaması ≥ 0.1 mm/h).
Modeller: ham p_ref | lojistik (Platt) [logit p_ref] | lojistik [logit p_ref, logit p_px,
öncü, şimdi-ıslak, log uzaklık]. Doğrulama: zamanda bitişik 4 blok (sızıntıyı azaltmak için).
Metrikler: Brier, BSS (iklim = eğitim frekansı), güvenilirlik tablosu, ROC-AUC.
"""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

d = np.load("../experiments/results/exp007_samples.npz")
y = d["y"].astype(float)
eps = 1e-3
lg = lambda p: np.log(np.clip(p, eps, 1 - eps) / (1 - np.clip(p, eps, 1 - eps)))
X_full = np.column_stack([lg(d["p_ref"]), lg(d["p_px"]), d["lead"], d["now_wet"].astype(float),
                          np.log1p(d["dist"])])
FEATS = {"platt": [0], "full": [0, 1, 2, 3, 4]}


def fit(X, y, l2=1e-3):
    X1 = np.column_stack([np.ones(len(X)), X])
    mu, sd = X1[:, 1:].mean(0), X1[:, 1:].std(0) + 1e-9
    X1[:, 1:] = (X1[:, 1:] - mu) / sd

    def f(w):
        z = X1 @ w
        ll = np.logaddexp(0, z) - y * z
        g = X1.T @ (1 / (1 + np.exp(-z)) - y)
        return ll.mean() + l2 * (w[1:] ** 2).sum(), g / len(y) + 2 * l2 * np.r_[0, w[1:]]
    w = minimize(f, np.zeros(X1.shape[1]), jac=True, method="L-BFGS-B").x
    return lambda Xn: 1 / (1 + np.exp(-(w[0] + ((Xn - mu) / sd) @ w[1:]))), w


def auc(p, y):
    o = np.argsort(p)
    r = np.empty(len(p)); r[o] = np.arange(1, len(p) + 1)
    n1 = y.sum(); n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / max(n1 * n0, 1))


def reliability(p, y, bins=np.linspace(0, 1, 11)):
    b = np.clip(np.digitize(p, bins) - 1, 0, len(bins) - 2)
    return [{"bin": f"{bins[k]:.1f}-{bins[k + 1]:.1f}", "n": int((b == k).sum()),
             "p_mean": round(float(p[b == k].mean()), 3) if (b == k).any() else None,
             "obs_freq": round(float(y[b == k].mean()), 3) if (b == k).any() else None} for k in range(len(bins) - 1)]


case = d["case"]
uc = np.unique(case)
folds = np.array_split(uc, 4)
pred = {"extrap_komsuluk": d["p_ext"].astype(float), "raw": d["p_ref"].astype(float), "platt": np.zeros(len(y)), "full": np.zeros(len(y))}
clim = np.zeros(len(y))
for fc in folds:
    te = np.isin(case, fc)
    clim[te] = y[~te].mean()
    for name, cols in FEATS.items():
        m, _ = fit(X_full[~te][:, cols], y[~te])
        pred[name][te] = m(X_full[te][:, cols])

out = {"n": int(len(y)), "base_rate": round(float(y.mean()), 4), "n_cases": int(len(uc)), "models": {}}
bs_clim = float(((clim - y) ** 2).mean())
for name, p in pred.items():
    bs = float(((p - y) ** 2).mean())
    per_lead = {int(L): round(float(((p[d["lead"] == L] - y[d["lead"] == L]) ** 2).mean()), 4)
                for L in np.unique(d["lead"])}
    out["models"][name] = {"brier": round(bs, 4), "bss_vs_clim": round(1 - bs / bs_clim, 3),
                           "auc": round(auc(p, y), 3), "brier_by_lead": per_lead, "reliability": reliability(p, y)}
_, w = fit(X_full[:, FEATS["platt"]], y)
out["platt_weights_std"] = np.round(w, 3).tolist()
Path("../experiments/results/exp007_calibration.json").write_text(json.dumps(out, indent=1))
print(f"n={out['n']} taban oran={out['base_rate']} vaka={out['n_cases']}")
print("| model | Brier | BSS (iklim) | AUC |\n|---|---|---|---|")
for k, v in out["models"].items():
    print(f"| {k} | {v['brier']} | {v['bss_vs_clim']} | {v['auc']} |")
print("güvenilirlik (ham):")
for r in out["models"]["raw"]["reliability"]:
    print(" ", r)
print("güvenilirlik (platt):")
for r in out["models"]["platt"]["reliability"]:
    print(" ", r)
