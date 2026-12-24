---
title: "Nowcast verification metrics – categorical (POD/FAR/CSI/ETS), FSS, CRPS, Brier/reliability, rank histogram, onset timing error + pysteps.verification API"
link: "https://pysteps.readthedocs.io/en/stable/pysteps_reference/verification.html"
year: 2008
kind: paper
tags: [verification, csi, ets, fss, crps, brier, reliability, rank-histogram, onset-timing, pysteps]
relevance: 3
status: read
---

# Verification metrics (concept card)

## TL;DR
- **Grid verification:** contingency scores (POD, FAR, CSI, ETS, frequency BIAS) at the 0.1 / 1 / 5 mm/h thresholds and the scale-dependent **FSS** (Roberts & Lean 2008). For ensembles: **CRPS** (Hersbach 2000) and the **rank histogram** (Hamill 2001). For probabilities: **Brier/BSS + reliability diagram + ROC** (Wilks). All are in `pysteps.verification` (one exception below).
- **Point product ("starts in 12 min, lasts ~20 min"):** grid scores are not enough. At the Girne (Kyrenia) pixel we need the **onset/end timing error** (Δt, MAE, hit rate within a ±5/±10 min tolerance), the **duration error** and event-based POD/FAR. These are not in pysteps; we have to write them.
- **Always report the references:** Eulerian persistence (the last observation stays fixed) and Lagrangian persistence (advection only). "Skill" is measured against these two.

## What it means for cynowcast
- **EXP-verif (harness):** store the t+0…60 min fields of every nowcast run. As observations arrive (~9.3 min radar cadence), accumulate `det_cat_fct_accum`, `fss_accum`, `CRPS_accum`, `rankhist_accum`, `reldiag_accum` for each lead time. This `_init/_accum/_compute/_merge` interface is an exact fit for online verification, i.e. verification that runs without keeping an archive in memory. This matters for our disk limit (16 GB).
- **Ground truth levels:** (1) Grid: the next radar scan (QPE). This is radar-vs-radar verification and does not see QPE errors. (2) Point, hourly: OGIMET 17510 Kyrenia `ww` code (`ogimet-synop.md`). (3) Point, 10 min: DoM AWS (`cyprus-dom-aws.md`, ~20 km from Girne).
- The "confidence" text shown to the user should be calibrated from our own reliability diagram. For example, when we say "70%", does it really rain ~70% of the time? See the Kurki 2025 probability calibration card (`kurki-2025-probability-calibration.md`).

## Details

### 1. Contingency scores (above threshold u = event)
H = hits, M = misses, F = false alarms, R = correct negatives, N = H+M+F+R.
- POD = H/(H+M). FAR = F/(H+F) (false alarm **ratio**). POFD/FA = F/(F+R) (false alarm **rate**, for ROC).
- CSI = H/(H+M+F). BIAS = (H+F)/(H+M): >1 overforecast, <1 underforecast.
- ETS (= GSS) = (H − H_r)/(H+M+F − H_r), H_r = (H+M)(H+F)/N. ETS removes chance hits. 1 is perfect, ≤0 means no skill.
- HSS = 2(HR − FM)/[(H+M)(M+R) + (H+F)(F+R)]. HK = POD − POFD. SEDI is suited to rare events.
- **Recommended thresholds:** **0.1 mm/h** (rain yes/no, onset definition; the typical no-rain threshold in pysteps), **1 mm/h** (noticeable rain, umbrella needed), **5 mm/h** (heavy, convective cell). Optional **10 mm/h** (Cyprus winter convection). In Pulkkinen 2019, the useful skill horizon for Switzerland is ~3 h at 0.1 mm/h and ~45 min at 5 mm/h; at high thresholds our 60 min target will be hard.
- Note: CSI and ETS are sensitive to the base rate. When comparing across events/seasons, report them together with BIAS.

### 2. FSS – Fractions Skill Score (Roberts & Lean 2008, *Mon. Wea. Rev.* 136:78–97, doi:10.1175/2007MWR2123.1)
- Binary field at threshold u → fractions P_f, P_o within an n×n window →
  FBS = (1/N) Σ (P_f − P_o)², FBS_worst = (1/N)[Σ P_f² + Σ P_o²], **FSS = 1 − FBS/FBS_worst** ∈ [0,1].
- "Useful" threshold: **FSS ≥ 0.5 + f_o/2** (f_o = observed event fraction). In practice ≈0.5. The pysteps example notebook also uses the ">0.5 = useful" reading.
- Scales: with a ~1 km grid, 1, 3, 5, 9, 17, 33 km. For the Girne point product, **FSS at the ~5–10 km scale** represents the skill of the "rain around Girne" question.

### 3. CRPS (ensemble/probabilistic continuous score)
- CRPS(F, y) = ∫ [F(x) − 1{x ≥ y}]² dx. For an ensemble, CRPS = E|X − y| − ½ E|X − X′| (Gneiting & Raftery 2007). For a deterministic forecast it reduces to MAE, so ensemble and deterministic forecasts can be compared directly. Unit mm/h, smaller is better.
- pysteps `CRPS` uses the Hersbach (2000, *Wea. Forecasting* 15:559–570) ensemble algorithm (sorted members, α/β coefficients). CRPSS = 1 − CRPS/CRPS_ref (ref = Lagrangian persistence).

### 4. Brier score, reliability, ROC (Wilks, *Statistical Methods in the Atmospheric Sciences*)
- BS = (1/N) Σ (p_i − o_i)², o_i ∈ {0,1}. Murphy decomposition: **BS = REL − RES + UNC**; UNC = ō(1−ō). BSS = 1 − BS/BS_clim.
- **Reliability diagram:** forecast probability bins (10 bins) are compared with observed frequency. Diagonal = calibrated. Below it means over-confident, above it means under-confident. Plot the sample-count histogram (sharpness) alongside.
- **ROC:** POD and POFD across probability thresholds; AUC 0.5 = no skill. Pulkkinen 2019: AUC ~0.9 at 2 h with n=48 members for 0.1 mm/h.
- ⚠️ pysteps has **no** probabilistic Brier function. `det_cont_fct(..., scores="brier_score")` actually returns **RV = 1 − MSE/var(obs)** (MSE skill score). For Brier, use `np.mean((P - O)**2)` or `sklearn.metrics.brier_score_loss`.

### 5. Rank histogram (Talagrand; Hamill 2001, *Mon. Wea. Rev.* 129:550–560)
- The rank of the observation within an n-member ensemble, n+1 bins. Flat = good dispersion, **U-shape = underdispersive** (overconfident), ∩-shape = overdispersive, skewed = bias. pysteps `rankhist(X_f, X_o, X_min)`: threshold for ties below X_min. Pass 0.1 mm/h to keep dry pixels from dominating.
- Note: a flat histogram is necessary but not sufficient (Hamill 2001). Read the rank histogram together with the reliability diagram.

### 6. Onset/end timing metrics (point product; our definition)
At each nowcast issue (issue time t₀), for the Girne pixel or a k×k neighbourhood (e.g. 3×3 km max/mean):
- **Forecast onset** t_f = the first minute after t₀ with R_f ≥ u (or P(R ≥ u) ≥ p*). **Observed onset** t_o is found with the same definition from radar QPE or a gauge.
- Event-based contingency: an event is when it is dry at t₀ and rain starts within 60 min (t_o exists). If |t_f − t_o| ≤ τ, it is a **hit** (τ = 5 and 10 min). Forecast but no event: false alarm. Event but no forecast: miss. From these come **event-POD, event-FAR, event-CSI**.
- For hits, the distribution of **Δt = t_f − t_o**: median (systematic early/late), **MAE(Δt)**, and a breakdown by lead time (observed onset t₀+0–15, 15–30, 30–60 min).
- **Duration / end-time error:** Δt_end and the duration ratio d_f/d_o. Measures the accuracy of the "lasts ~20 min" text.
- **User-centred version:** "Warning time" = t_o − (t₀ of the first correct warning). This is the most meaningful number for push notifications.
- Because the radar cadence is ~9.3 min and gauges are 10 min, τ < 5 min is meaningless. The observed onset is also uncertain by ±5 min (scan time + interpolation).
- For intermittent rain, a single onset definition needs a **minimum dry gap** (e.g. ≥15 min dry → new event). This must be fixed.

### 7. pysteps.verification API (verified on master)
- `get_method(name, type="deterministic"|"ensemble"|"probabilistic")`. Deterministic names: `acc, bias, csi, fa, far, gss, hk, hss, mcc, pod, sedi` (categorical, need `thr=`), `beta, corr_p, corr_s, drmse, mae, mse, me, nmse, rmse, rv, scatter` (continuous), `binary_mse, fss, sal`. Ensemble: `ens_skill, ens_spread, rankhist`. Probabilistic: `crps, reldiag, roc`.
- Functions (all have `_init/_accum/_merge/_compute` counterparts):
  - `detcatscores.det_cat_fct(pred, obs, thr, scores="", axis=None)`: score names are case-insensitive. Outputs: ACC, BIAS, CSI, ETS, F1, FA, FAR, GSS, HK, HSS, MCC, POD, SEDI.
  - `detcontscores.det_cont_fct(pred, obs, scores="", axis=None, conditioning=None, thr=0.0)`
  - `spatialscores.fss(X_f, X_o, thr, scale)` (scale is the window in pixels), `intensity_scale(X_f, X_o, name, thrs, scales=None, wavelet="Haar")` (Casati 2004), `binary_mse(...)`
  - `probscores.CRPS(X_f, X_o)` (X_f: (k,m,n)), `reldiag(P_f, X_o, X_min, n_bins=10, min_count=10)`, `ROC_curve(P_f, X_o, X_min, n_prob_thrs=10, compute_area=False)`
  - `ensscores.rankhist(X_f, X_o, X_min=None, normalize=True)`, `ensemble_skill(X_f, X_o, metric, **kw)`, `ensemble_spread(X_f, metric, **kw)`
  - `salscores.sal(...)` (Wernli 2008 SAL), `lifetime.lifetime(X_s, X_t, rule="1/e")`
  - `plots.plot_rankhist`, `plot_reldiag`, `plot_ROC`, `plot_intensityscale`
- Example (online accumulation):
  ```python
  from pysteps.verification import detcatscores as dc, spatialscores as ss, probscores as ps
  cat = {u: dc.det_cat_fct_init(u) for u in (0.1, 1.0, 5.0)}
  fss = {(u, s): ss.fss_init(u, s) for u in (0.1, 1.0, 5.0) for s in (1, 5, 9, 17)}
  crps = ps.CRPS_init()
  # as each (forecast, obs) pair arrives:
  for u in cat: dc.det_cat_fct_accum(cat[u], R_f_det, R_o)
  for k in fss: ss.fss_accum(fss[k], R_f_det, R_o)
  ps.CRPS_accum(crps, R_f_ens, R_o)
  # at the end: dc.det_cat_fct_compute(cat[1.0], ["POD","FAR","CSI","ETS","BIAS"]); ss.fss_compute(...); ps.CRPS_compute(crps)
  ```

## Open questions
- Radar-vs-radar verification hides QPE error. It is unclear how well gauge-based verification represents Girne, given the ~20 km distance and the gauge being on the other side of the mountain.
- Onset threshold: 0.1 mm/h, or the ~0.3–0.5 mm/h that users notice? It should be calibrated with user feedback.
- Before fixing the tolerance τ and dry-gap parameters, a sensitivity analysis should be done with one winter season of data.
- Because the sample size will be small (Cyprus has a limited number of rainy days per year), confidence intervals should be given with a **block bootstrap by event day**. Consecutive nowcasts are not independent.
- The `reldiag_compute` return value (r, f) and the `ROC_curve` area computation details should be tested once in code.
