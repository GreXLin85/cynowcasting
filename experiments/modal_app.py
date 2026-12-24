"""Modal üzerinde ağır deneyler (EXP-007 ML, EXP-009 ağır CPU backtest'leri).

Veri: `modal volume put cynowcast data/modal/frames_lowest.npz /frames_lowest.npz`
(yerel kompozit arşivi, float16). Vakalar yereldeki exp_main.json `_meta.case_t0` listesiyle aynı.

  modal run experiments/modal_app.py::heavy      # 1 km STEPS / LINDA, vaka parçaları paralel
  modal run experiments/modal_app.py::ml         # GPU: TinyUNet (sıfırdan), RainNet (hazır + ince ayar), gün-dışarıda CV
  modal run experiments/modal_app.py::blend      # EXP-010: STEPS + RainNet nokta örneklemi (priority kompozit)
Sonuçlar yerelde experiments/results/modal_*.json.
"""
from __future__ import annotations

import json
import pickle  # yalnızca kendi Modal fonksiyonlarımızın döndürdüğü baytlar (güvenilir kaynak)
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
app = modal.App("cynowcast-exp")
vol = modal.Volume.from_name("cynowcast")

base = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("libgl1", "libglib2.0-0")
    .uv_pip_install("numpy==2.5.5", "scipy==1.18.1", "xarray==2026.12.0", "pysteps==2.1.0", "h5py==3.16.0", "hdf5plugin==7.1.0",
                    "pyproj==3.8.0", "rasterio==1.5.2", "scikit-image==0.26.0", "matplotlib==3.11.2",
                    "dask==2026.11.0", "opencv-python-headless", "jsmin", "jsonschema", "requests")
    .env({"CYNOWCAST_DATA": "/tmp/cyd", "PYTHONPATH": "/root/src"})
)
gpu_image = base.uv_pip_install("torch")
base = base.add_local_dir(ROOT / "engine/src/cynowcast", "/root/src/cynowcast", ignore=["**/__pycache__"])
gpu_image = gpu_image.add_local_dir(ROOT / "engine/src/cynowcast", "/root/src/cynowcast", ignore=["**/__pycache__"])


def load_frames(name: str = "frames_lowest.npz"):
    import numpy as np
    from datetime import datetime
    from cynowcast.composite.series import Frame
    d = np.load(f"/data/{name}")
    return [Frame(datetime.fromisoformat(t), z.astype(np.float32), q.astype(np.float32), ())
            for t, z, q in zip(d["times"], d["dbz"], d["q"])]


def cases_for(frames, t0s):
    from cynowcast.eval.backtest import case_indices, make_cases
    want = set(t0s)
    idx = [i for i in case_indices(frames, min_wet=0.0) if str(frames[i].time) in want]
    return make_cases(frames, idx=idx)


# ------------------------------------------------------------------ CPU: ağır backtest
@app.function(image=base, cpu=8, memory=16384, timeout=3 * 3600, volumes={"/data": vol})
def bt_chunk(cfg: dict, t0s: list[str]) -> bytes:
    from cynowcast.eval.backtest import accumulate
    cases = cases_for(load_frames(), t0s)
    acc = accumulate(cases, cfg["method"], motion=cfg.get("motion", "LK"), n_ens=cfg.get("n_ens", 10),
                     scale=cfg.get("scale", 1))
    acc["n_cases_chunk"] = len(cases)
    return pickle.dumps(acc)


@app.local_entrypoint()
def heavy(chunk: int = 4):
    from importlib import import_module
    import sys
    sys.path.insert(0, str(ROOT / "engine/src"))
    bt = import_module("cynowcast.eval.backtest")
    t0s = json.loads((ROOT / "experiments/results/exp_main.json").read_text())["_meta"]["case_t0"]
    cfgs = {"steps10/LK@1km": {"method": "steps", "n_ens": 10},
            "steps20/LK@1km": {"method": "steps", "n_ens": 20},
            "linda/LK@1km": {"method": "linda"},
            "steps20/VET@2km": {"method": "steps", "n_ens": 20, "motion": "VET", "scale": 2}}
    jobs = [(name, cfg, t0s[i:i + chunk]) for name, cfg in cfgs.items() for i in range(0, len(t0s), chunk)]
    out_path = ROOT / "experiments/results/modal_heavy.json"
    res = json.loads(out_path.read_text()) if out_path.exists() else {}
    jobs = [j for j in jobs if j[0] not in res]
    accs: dict[str, list] = {}
    for (name, _, _), r in zip(jobs, bt_chunk.starmap([(c, t) for _, c, t in jobs], return_exceptions=True,
                                                       wrap_returned_exceptions=False)):
        if isinstance(r, Exception):
            print("HATA", name, repr(r)[:300])
            continue
        accs.setdefault(name, []).append(pickle.loads(r))
    for name, lst in accs.items():
        res[name] = bt.summarize(bt.merge(lst), 6)
        print(name, "csi0.1", res[name]["csi_0.1"], "brier", res[name].get("brier_0.1"), "n", res[name]["n_cases"])
    out_path.write_text(json.dumps(res, indent=1, default=str))


# ------------------------------------------------------------------ GPU: ML
@app.function(image=gpu_image, gpu="A10G", cpu=8, memory=32768, timeout=3 * 3600, volumes={"/data": vol})
def ml_fold(test_day: str, t0s: list[str], epochs: int = 40, ft_epochs: int = 3, max_test: int = 0) -> bytes:
    import time
    import numpy as np
    import requests
    import torch
    import torch.nn as nn
    import torch.nn.functional as Fn
    from cynowcast.composite.series import dbz_to_rain
    from cynowcast.eval.backtest import accumulate
    from cynowcast.nowcast.methods import Forecast, forecast

    dev = "cuda"
    torch.manual_seed(0)
    frames = load_frames()
    R = np.stack([dbz_to_rain(f.dbz) for f in frames])           # (N, 512, 512), NaN = gözlem yok
    ts = np.array([f.time.timestamp() for f in frames])
    day = np.array([str(f.time)[:10] for f in frames])
    NH, NL = 4, 6

    def windows(sel_day_ok):
        out = []
        for i in range(NH - 1, len(frames) - NL):
            w = slice(i - NH + 1, i + NL + 1)
            if np.max(np.diff(ts[w])) > 900 or not sel_day_ok(day[w]):
                continue
            out.append(i)
        return out

    train_idx = windows(lambda d: (d != test_day).all())
    test_cases = [c for c in cases_for(frames, t0s) if str(c.t0)[:10] == test_day]
    if max_test:
        test_cases = test_cases[:max_test]
    lg = lambda r: np.log(np.nan_to_num(r, nan=0.0) + 0.01).astype(np.float32)

    # --- 2 km TinyUNet: 4 log-yağış + 1 gözlem maskesi → 6 log-yağış + 6 P(≥0.1) logit
    def coarse(a):  # (..., 512, 512) → (..., 256, 256) nanmean
        s = a.reshape(a.shape[:-2] + (256, 2, 256, 2))
        with np.errstate(invalid="ignore"):
            return np.nanmean(s, axis=(-3, -1))

    Rc = coarse(R)
    Xc = np.stack([lg(Rc[i - NH + 1:i + 1]) for i in train_idx])
    Mc = np.stack([(~np.isnan(Rc[i])).astype(np.float32) for i in train_idx])[:, None]
    Yc = np.stack([Rc[i + 1:i + NL + 1] for i in train_idx])
    Ymask = ~np.isnan(Yc)
    print(f"[{test_day}] train windows {len(train_idx)}, test cases {len(test_cases)}", flush=True)

    class TinyUNet(nn.Module):
        def __init__(self, cin=5, cout=12, w=32):
            super().__init__()
            blk = lambda i, o: nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(),
                                             nn.Conv2d(o, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU())
            self.e1, self.e2, self.e3, self.e4 = blk(cin, w), blk(w, 2 * w), blk(2 * w, 4 * w), blk(4 * w, 8 * w)
            self.d3, self.d2, self.d1 = blk(12 * w, 4 * w), blk(6 * w, 2 * w), blk(3 * w, w)
            self.out = nn.Conv2d(w, cout, 1)
            self.p, self.u = nn.MaxPool2d(2), nn.Upsample(scale_factor=2, mode="bilinear")

        def forward(self, x):
            a = self.e1(x); b = self.e2(self.p(a)); c = self.e3(self.p(b)); d = self.e4(self.p(c))
            c = self.d3(torch.cat([self.u(d), c], 1)); b = self.d2(torch.cat([self.u(c), b], 1))
            a = self.d1(torch.cat([self.u(b), a], 1))
            return self.out(a)

    def aug(*ts_):
        k = np.random.randint(4); f = np.random.rand() < 0.5
        out = []
        for t in ts_:
            t = torch.rot90(t, k, (-2, -1))
            out.append(torch.flip(t, (-1,)) if f else t)
        return out

    net = TinyUNet().to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    X_t = torch.tensor(np.concatenate([Xc, Mc], 1)); Y_t = torch.tensor(np.nan_to_num(Yc))
    W_t = torch.tensor(Ymask.astype(np.float32))
    n = len(X_t); bs = 16; steps = epochs * max(n // bs, 1)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps)
    t = time.time()
    net.train()
    for s in range(steps):
        b = np.random.randint(0, n, bs)
        x, y, w = aug(X_t[b].to(dev), Y_t[b].to(dev), W_t[b].to(dev))
        o = net(x)
        reg = (torch.abs(o[:, :NL] - torch.log(y + 0.01)) * w).sum() / w.sum()
        cls = (Fn.binary_cross_entropy_with_logits(o[:, NL:], (y >= 0.1).float(), reduction="none") * w).sum() / w.sum()
        loss = reg + cls
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if s % 200 == 0:
            print(f"  tiny step {s}/{steps} loss {loss.item():.3f}", flush=True)
    tiny_train_s = time.time() - t
    net.eval()

    # --- RainNet (DWD ön-eğitimli, Keras h5 → torch)
    class RainNet(nn.Module):
        def __init__(self, cin=4):
            super().__init__()
            blk = lambda i, o: nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.ReLU(), nn.Conv2d(o, o, 3, padding=1), nn.ReLU())
            self.e1, self.e2, self.e3, self.e4, self.e5 = blk(cin, 64), blk(64, 128), blk(128, 256), blk(256, 512), blk(512, 1024)
            self.d6, self.d7, self.d8, self.d9 = blk(1536, 512), blk(768, 256), blk(384, 128), blk(192, 64)
            self.c9 = nn.Sequential(nn.Conv2d(64, 2, 3, padding=1), nn.ReLU(), nn.Conv2d(2, 1, 1))
            self.p, self.u = nn.MaxPool2d(2), nn.Upsample(scale_factor=2)

        def forward(self, x):
            c1 = self.e1(x); c2 = self.e2(self.p(c1)); c3 = self.e3(self.p(c2)); c4 = self.e4(self.p(c3)); c5 = self.e5(self.p(c4))
            u = self.d6(torch.cat([self.u(c5), c4], 1)); u = self.d7(torch.cat([self.u(u), c3], 1))
            u = self.d8(torch.cat([self.u(u), c2], 1)); u = self.d9(torch.cat([self.u(u), c1], 1))
            return self.c9(u)

    wpath = Path("/data/rainnet_weights.h5")
    if not wpath.exists():
        r = requests.get("https://zenodo.org/api/records/3630429/files/rainnet_weights.h5/content", timeout=600)
        r.raise_for_status(); wpath.write_bytes(r.content); vol.commit()
    import h5py
    with h5py.File(wpath, "r") as h:
        g = h["model_weights"] if "model_weights" in h else h
        convs = []
        def visit(name, obj):
            if isinstance(obj, h5py.Dataset) and "kernel" in name:
                convs.append(name)
        g.visititems(visit)
        num = lambda s: int(s.split("/")[0].split("_")[-1]) if s.split("/")[0].split("_")[-1].isdigit() else 0
        convs.sort(key=num)
        rn = RainNet()
        tconvs = [m for m in rn.modules() if isinstance(m, nn.Conv2d)]
        assert len(convs) == len(tconvs), (len(convs), len(tconvs), convs[:3])
        for kname, m in zip(convs, tconvs):
            k = np.array(g[kname]); bname = kname.replace("kernel", "bias")
            assert k.shape[::-1][:2] == (m.out_channels, m.in_channels), (kname, k.shape)
            m.weight.data = torch.tensor(k).permute(3, 2, 0, 1).contiguous()
            m.bias.data = torch.tensor(np.array(g[bname]))
    rn = rn.to(dev).eval()
    rn_in = lambda r: torch.tensor(np.log(np.nan_to_num(r, nan=0.0) / 12 + 0.01)[None].astype(np.float32), device=dev)

    def rn_predict(model, hist):
        x = rn_in(hist)  # (1, 4, 512, 512)
        outs = []
        with torch.no_grad():
            for _ in range(NL):
                y = model(x)
                outs.append(y)
                x = torch.cat([x[:, 1:], y], 1)
        o = torch.cat(outs, 1)[0].cpu().numpy()
        return np.clip((np.exp(o) - 0.01) * 12, 0, None)

    # RainNet ince ayar (tek adım, 1 km, bizim kadansımız)
    rn_ft = RainNet().to(dev); rn_ft.load_state_dict(rn.state_dict()); rn_ft.train()
    opt2 = torch.optim.Adam(rn_ft.parameters(), 1e-4)
    pairs_ = [i for i in train_idx]
    t = time.time()
    for ep in range(ft_epochs):
        np.random.shuffle(pairs_)
        for k in range(0, len(pairs_), 2):
            b = pairs_[k:k + 2]
            x = torch.cat([rn_in(R[i - NH + 1:i + 1]) for i in b])
            y = torch.cat([rn_in(R[i + 1:i + 2]) for i in b])
            w = torch.tensor(np.stack([~np.isnan(R[i + 1]) for i in b])[:, None].astype(np.float32), device=dev)
            x, y, w = aug(x, y, w)
            loss = (torch.log(torch.cosh(rn_ft(x) - y)) * w).sum() / w.sum()
            opt2.zero_grad(); loss.backward(); opt2.step()
        print(f"  rainnet ft epoch {ep} loss {loss.item():.4f}", flush=True)
    rn_ft_s = time.time() - t
    rn_ft.eval()

    # --- değerlendirme: aynı vakalar, aynı maske (extrap'ın taşınmış gözlem maskesi)
    def tiny_predict(hist, leads):
        t = time.perf_counter()
        hc = coarse(hist)
        x = np.concatenate([lg(hc), (~np.isnan(hc[-1:])).astype(np.float32)])[None]
        with torch.no_grad():
            o = net(torch.tensor(x, device=dev))[0].cpu().numpy()
        det = np.clip(np.exp(o[:NL]) - 0.01, 0, None)
        p = 1 / (1 + np.exp(-o[NL:]))
        det, p = (np.repeat(np.repeat(a, 2, -2), 2, -1) for a in (det, p))
        ref = forecast("extrap", hist, leads, scale=2)
        return Forecast(det.astype(np.float32), None, ref.obs, ref.velocity, time.perf_counter() - t, {"p": p})

    def rn_wrap(model):
        def f(hist, leads):
            t = time.perf_counter()
            det = rn_predict(model, hist)
            ref = forecast("extrap", hist, leads, scale=2)
            return Forecast(det.astype(np.float32), None, ref.obs, ref.velocity, time.perf_counter() - t, {})
        return f

    out = {"test_day": test_day, "n_train": len(train_idx), "n_test": len(test_cases),
           "tiny_train_s": round(tiny_train_s), "rainnet_ft_s": round(rn_ft_s)}
    accs = {}
    if test_cases:
        accs["extrap/LK@2km"] = accumulate(test_cases, "extrap", scale=2)
        accs["steps20/LK@2km"] = accumulate(test_cases, "steps", n_ens=20, scale=2)
        accs["tinyunet@2km"] = accumulate(test_cases, predict=tiny_predict)
        accs["rainnet(DWD)"] = accumulate(test_cases, predict=rn_wrap(rn))
        accs["rainnet-ft"] = accumulate(test_cases, predict=rn_wrap(rn_ft))
        # P(≥0.1) Brier: TinyUNet olasılık başı vs STEPS üyeleri vs extrap (0/1) — aynı geçerli pikseller
        bri = {k: np.zeros((NL, 2)) for k in ("tinyunet_p", "steps20_p", "extrap_01")}
        for c in test_cases:
            ft = tiny_predict(c.hist, list(range(1, NL + 1)))
            fs = forecast("steps", c.hist, list(range(1, NL + 1)), n_ens=20, scale=2)
            valid = (~np.isnan(c.truth)) & (ft.obs > 0.5)
            o = np.nan_to_num(c.truth) >= 0.1
            ps = {"tinyunet_p": ft.info["p"], "steps20_p": (fs.ens >= 0.1).mean(0),
                  "extrap_01": (forecast("extrap", c.hist, list(range(1, NL + 1)), scale=2).det >= 0.1).astype(float)}
            for k, p in ps.items():
                for L in range(NL):
                    m = valid[L]
                    bri[k][L] += (((p[L] - o[L]) ** 2)[m].sum(), m.sum())
        out["brier_sums"] = {k: v.tolist() for k, v in bri.items()}
    return pickle.dumps({"meta": out, "accs": accs})


@app.local_entrypoint()
def ml(epochs: int = 40, ft_epochs: int = 3, max_test: int = 0, days: str = ""):
    import sys
    import numpy as np
    sys.path.insert(0, str(ROOT / "engine/src"))
    from cynowcast.eval import backtest as bt
    t0s = json.loads((ROOT / "experiments/results/exp_main.json").read_text())["_meta"]["case_t0"]
    days = days.split(",") if days else sorted({t[:10] for t in t0s})
    res = {"folds": [], "results": {}}
    all_accs: dict[str, list] = {}
    bri_tot = {}
    for r in ml_fold.starmap([(d, t0s, epochs, ft_epochs, max_test) for d in days], return_exceptions=True,
                             wrap_returned_exceptions=False):
        if isinstance(r, Exception):
            print("HATA", repr(r)[:500]); continue
        r = pickle.loads(r)
        res["folds"].append(r["meta"] | {"brier_sums": None})
        for k, a in r["accs"].items():
            all_accs.setdefault(k, []).append(a)
        for k, v in (r["meta"].get("brier_sums") or {}).items():
            bri_tot[k] = bri_tot.get(k, 0) + np.array(v)
    for k, lst in all_accs.items():
        res["results"][k] = bt.summarize(bt.merge(lst), 6)
    res["brier_0.1"] = {k: np.round(v[:, 0] / v[:, 1], 4).tolist() for k, v in bri_tot.items()}
    (ROOT / f"experiments/results/modal_ml{'_smoke' if max_test else ''}.json").write_text(json.dumps(res, indent=1, default=str))
    print(bt.table(res["results"]))
    print(bt.table(res["results"], keys=("csi_0.1", "pod_0.1", "far_0.1")))
    print("Brier", res["brier_0.1"])


# ------------------------------------------------------------------ CPU: EXP-008 nokta olayları (+ EXP-007 örneklemi)
@app.function(image=base.add_local_file(ROOT / "experiments/exp008_point_events.py", "/root/work/experiments/exp008.py"),
              cpu=8, memory=16384, timeout=2 * 3600, volumes={"/data": vol})
def point_exp(max_cases: int = 40) -> dict:
    import os
    import runpy
    import sys
    import cynowcast.composite.series as series
    series.frames = lambda *a, **k: load_frames()  # yerel arşiv yerine volume'deki kompozitler
    os.makedirs("/root/work/engine", exist_ok=True)
    os.chdir("/root/work/engine")
    sys.argv = ["exp008", str(max_cases)]
    runpy.run_path("/root/work/experiments/exp008.py", run_name="__main__")
    res = Path("/root/work/experiments/results")
    return {p.name: p.read_bytes() for p in res.iterdir()}


@app.local_entrypoint()
def point(max_cases: int = 40):
    out = point_exp.remote(max_cases)
    for name, data in out.items():
        (ROOT / "experiments/results" / name).write_bytes(data)
        print("yazıldı", name, len(data))


# ------------------------------------------------------------------ EXP-010: RainNet karması için nokta örneklemi
CAL_DB = 12.5  # EXP-002/004 sağlam MFB; R ölçeği 10^(dB/16)


@app.function(image=gpu_image, gpu="A10G", cpu=8, memory=32768, timeout=2 * 3600, volumes={"/data": vol})
def blend_chunk(t0s: list[str], seed: int = 0, n_pts: int = 600) -> bytes:
    import time
    import numpy as np
    from scipy.ndimage import distance_transform_edt, uniform_filter
    from scipy.signal import fftconvolve
    from cynowcast.nowcast import rainnet
    from cynowcast.nowcast.methods import DT_S, forecast
    from cynowcast.point.events import _disk

    net = rainnet.load(Path("/data/rainnet_weights.h5"), "cuda")
    cases = cases_for(load_frames("frames_priority.npz"), t0s)
    rng = np.random.default_rng(seed)
    STEP_MIN, NL = DT_S / 60, 6
    cal = 10 ** (CAL_DB / 16)
    VARS = {"rn1": (1, 1.0), "rn1c": (1, cal), "rn2": (2, 1.0), "rn2c": (2, cal)}
    out = {k: [] for k in ("case", "i", "j", "now_wet", "dist", "y", "p_st", "p_ext", "m_st")}
    for v in VARS:
        out[v + "_f"], out[v + "_m"] = [], []
    timing = {"steps": 0.0, "rn": 0.0}

    def nb(field, k):  # disk ortalaması, kenarda yalnızca alan içi pikseller
        d = _disk(2.0 + 0.1 * (k + 1) * STEP_MIN).astype(np.float32)
        num = fftconvolve(field, d, mode="same")
        den = fftconvolve(np.ones_like(field), d, mode="same")
        return num / den

    for ci, c in enumerate(cases):
        t = time.time()
        fc = forecast("steps", c.hist, list(range(1, NL + 1)), n_ens=20, scale=2)
        timing["steps"] += time.time() - t
        ext = forecast("extrap", c.hist, list(range(1, NL + 1)), scale=2).det
        now = c.hist[-1]
        obs_now, wet_now = ~np.isnan(now), np.nan_to_num(now) >= 0.1
        truth = uniform_filter(np.nan_to_num(c.truth), size=(1, 3, 3)) >= 0.1
        tvalid = (~np.isnan(c.truth)).all(axis=0) & (fc.obs > 0.5).all(axis=0)
        dist = distance_transform_edt(~wet_now)
        ca = np.argwhere(obs_now & tvalid & (dist < 60))
        if len(ca) == 0:
            continue
        pts = ca[rng.choice(len(ca), size=min(n_pts, len(ca)), replace=False)]
        I, J = pts[:, 0], pts[:, 1]
        ens = np.nan_to_num(fc.ens)
        p_st = np.stack([nb((ens[:, k] >= 0.1).mean(0), k)[I, J] for k in range(NL)], 1)
        m_st = np.stack([nb(ens[:, k].mean(0), k)[I, J] for k in range(NL)], 1)
        p_ext = np.stack([nb((np.nan_to_num(ext[k]) >= 0.1).astype(np.float32), k)[I, J] for k in range(NL)], 1)
        for v, (sc, mul) in VARS.items():
            t = time.time()
            rn = rainnet.predict(net, c.hist * mul, NL, scale=sc, device="cuda") / mul
            timing["rn"] += time.time() - t
            out[v + "_f"].append(np.stack([nb((rn[k] >= 0.1).astype(np.float32), k)[I, J] for k in range(NL)], 1))
            out[v + "_m"].append(np.stack([nb(rn[k], k)[I, J] for k in range(NL)], 1))
        out["case"].append(np.full(len(pts), ci)); out["i"].append(I); out["j"].append(J)
        out["now_wet"].append(wet_now[I, J]); out["dist"].append(dist[I, J])
        out["y"].append(truth[:, I, J].T); out["p_st"].append(p_st); out["m_st"].append(m_st); out["p_ext"].append(p_ext)
        print(f"case {ci + 1}/{len(cases)} {c.t0:%m-%d %H:%M} pts {len(pts)}", flush=True)
    res = {k: np.concatenate(v) for k, v in out.items() if v}
    res["case_t0"] = np.array([str(c.t0) for c in cases])
    res["timing"] = np.array([timing["steps"], timing["rn"], len(cases)])
    return pickle.dumps(res)


@app.local_entrypoint()
def blend(stride: int = 2, chunk: int = 18, max_chunks: int = 0):
    import sys
    from datetime import datetime
    import numpy as np
    sys.path.insert(0, str(ROOT / "engine/src"))
    from cynowcast.composite.series import Frame
    from cynowcast.eval.backtest import case_indices
    d = np.load(ROOT / "data/modal/frames_priority.npz")
    F = [Frame(datetime.fromisoformat(t), z, q, ()) for t, z, q in zip(d["times"], d["dbz"], d["q"])]
    t0s = [str(F[i].time) for i in case_indices(F, min_wet=0.003)][::stride]
    jobs = [t0s[i:i + chunk] for i in range(0, len(t0s), chunk)]
    if max_chunks:
        jobs = jobs[:max_chunks]
    print("vaka", len(t0s), "parça", len(jobs))
    parts = []
    for k, r in enumerate(blend_chunk.starmap([(j, k) for k, j in enumerate(jobs)], return_exceptions=True,
                                              wrap_returned_exceptions=False)):
        if isinstance(r, Exception):
            print("HATA", repr(r)[:500]); continue
        parts.append(pickle.loads(r))
    off, merged = 0, {}
    for p in parts:
        p["case"] = p["case"] + off; off += len(p["case_t0"])
        for k, v in p.items():
            merged.setdefault(k, []).append(v[None] if k == "timing" else v)
    merged = {k: np.concatenate(v) for k, v in merged.items()}
    dst = ROOT / f"experiments/results/exp010_samples{'_smoke' if max_chunks else ''}.npz"
    np.savez_compressed(dst, **merged)
    tm = merged["timing"].sum(0)
    print("yazıldı", dst, "nokta", len(merged["y"]), f"steps {tm[0] / tm[2]:.1f}s/vaka, rainnet(4 varyant) {tm[1] / tm[2]:.2f}s/vaka")


# ------------------------------------------------------------------ EXP-014: yer doğrulaması için operasyonel tahmin
@app.function(image=gpu_image, cpu=8, memory=16384, timeout=3600, volumes={"/data": vol})
def ground_chunk(ks: list[int], want_times: list[str], cal: float, ij: dict, frames_name: str = "frames_priority.npz") -> bytes:
    """Operasyonel yol (STEPS + RainNet karması + point_series) — exp014_ground_verify.py ile birebir aynı."""
    import os
    import shutil
    import numpy as np
    os.makedirs("/tmp/cyd/models", exist_ok=True)
    shutil.copy("/data/rainnet_weights.h5", "/tmp/cyd/models/rainnet_weights.h5")
    from cynowcast.composite.series import dbz_to_rain
    from cynowcast.config import ENGINE
    from cynowcast.nowcast import blend
    from cynowcast.nowcast.methods import DT_S, forecast
    from cynowcast.point.events import point_series
    from datetime import datetime
    d = np.load(f"/data/{frames_name}")
    times = d["times"]
    dbz = d["dbz"]
    ts = np.array([datetime.fromisoformat(t).timestamp() for t in times])
    lead_min = np.arange(ENGINE["lead_step_min"], 60 + 1e-6, ENGINE["lead_step_min"])
    leads = list(lead_min / (DT_S / 60))
    out = {}
    for k, wt in zip(ks, want_times):
        assert str(times[k]) == wt, (times[k], wt)
        idx = range(k - ENGINE["n_hist"] + 1, k + 1)
        hist = np.stack([dbz_to_rain(dbz[x].astype(np.float32), *ENGINE["zr"]) for x in idx])
        gaps = np.flatnonzero(np.diff(ts[list(idx)]) > 900)
        if gaps.size:
            hist = hist[gaps[-1] + 1:]
        res = {}
        if hist.shape[0] >= 3 and np.nanmean(np.nan_to_num(hist[-1]) >= 0.1) > 1e-4:
            fc = forecast(ENGINE["method"], hist, leads, motion=ENGINE["motion"], n_ens=ENGINE["n_ens"],
                          t0=datetime.fromisoformat(wt), scale=ENGINE.get("scale", 1))
            ens = fc.ens * cal
            rn = blend.rn_fields(hist, lead_min) if hist.shape[0] >= 4 else None
            now = np.nan_to_num(hist[-1]) * cal
            now_obs = ~np.isnan(hist[-1])
            for s, (i, j) in ij.items():
                p_s = point_series(ens, fc.obs, lead_min, now, now_obs, i, j, thr=0.1 * cal).p_rain
                p_b = point_series(ens, fc.obs, lead_min, now, now_obs, i, j, thr=0.1 * cal, rn=rn).p_rain if rn is not None else p_s
                res[s] = (p_b, p_s)
        out[k] = res
        print(f"{wt} yağış={bool(res)}", flush=True)
    return pickle.dumps(out)


@app.local_entrypoint()
def ground(chunk: int = 6):
    import sys
    from datetime import datetime
    import numpy as np
    sys.path.insert(0, str(ROOT / "engine/src"))
    from cynowcast.calibration import current_offset_db
    from cynowcast.composite.grid import GRID
    from cynowcast.config import ENGINE
    from cynowcast.verify.ground import SYNOP_STATIONS, load_synop
    d = np.load(ROOT / "data/modal/frames_priority.npz")
    times = d["times"]
    ts = np.array([datetime.fromisoformat(t).timestamp() for t in times])
    obs = [r for r in load_synop() if r["wet"] is not None]
    obs = [r for r in obs if ts[0] + 3600 * 1.2 <= datetime.fromisoformat(r["t"]).timestamp() <= ts[-1]]

    def t0_index(T):
        k = int(np.searchsorted(ts, T - 3600, side="right") - 1)
        return k if k >= 3 and T - 3600 - ts[k] < 900 else None

    need = sorted({t0_index(datetime.fromisoformat(r["t"]).timestamp()) for r in obs} - {None})
    cache_p = ROOT / "experiments/results/exp014_fc.npz"
    cache = dict(np.load(cache_p, allow_pickle=True)["fc"].item()) if cache_p.exists() else {}
    todo = [k for k in need if k not in cache]
    cal = 10 ** (current_offset_db() / (10 * ENGINE["zr"][1]))
    ij = {s: tuple(int(v) for v in GRID.index(lat, lon)) for s, (_, lat, lon) in SYNOP_STATIONS.items()}
    jobs = [todo[i:i + chunk] for i in range(0, len(todo), chunk)]
    print("gereken", len(need), "önbellekte", len(need) - len(todo), "parça", len(jobs), "cal", round(cal, 3))
    for r in ground_chunk.starmap([(j, [str(times[k]) for k in j], cal, ij) for j in jobs],
                                  return_exceptions=True, wrap_returned_exceptions=False):
        if isinstance(r, Exception):
            print("HATA", repr(r)[:500]); continue
        cache.update(pickle.loads(r))
    np.savez_compressed(cache_p, fc=np.array(cache, dtype=object))
    print("önbellek", len(cache), "eksik", len([k for k in need if k not in cache]))


# ------------------------------------------------------------------ EXP-020: kompozit varyantlarıyla operasyonel tahmin
@app.local_entrypoint()
def union(step: int = 3, chunk: int = 8, limit: int = 0):
    import numpy as np
    m = np.load(ROOT / "data/modal/exp020_cases.npz", allow_pickle=True)
    ij = {str(s): tuple(int(v) for v in x) for s, x in zip(m["ids"], m["ij"])}
    ks = [int(k) for k in m["ks"]][::step]
    ks = ks[:limit] if limit else ks
    jobs = [(c, [str(m["times"][k]) for k in c], 10 ** (14.1 / 16), ij, f"frames_{v}.npz")
            for v in ("e20_priority", "e20_union", "e20_union3500") for c in (ks[i:i + chunk] for i in range(0, len(ks), chunk))]
    print("vaka", len(ks), "iş", len(jobs), flush=True)
    res: dict = {}
    for j, r in zip(jobs, ground_chunk.starmap(jobs, return_exceptions=True, wrap_returned_exceptions=False)):
        if isinstance(r, Exception):
            print("HATA", j[4], repr(r)[:300]); continue
        res.setdefault(j[4][11:-4], {}).update({j[1][j[0].index(k)]: v for k, v in pickle.loads(r).items()})
    (ROOT / "experiments/results/exp020_fc.pkl").write_bytes(pickle.dumps(res))
    print({k: len(v) for k, v in res.items()})


# ------------------------------------------------------------------ EXP-021: parazit filtreli kompozitle aynı vakalar
@app.local_entrypoint()
def rfi(step: int = 3, chunk: int = 12):
    """EXP-020 ile aynı vakalar/ofset; yalnızca filtreli kompozit (filtresiz = exp020_fc.pkl['union3500'])."""
    import numpy as np
    m = np.load(ROOT / "data/modal/exp020_cases.npz", allow_pickle=True)
    new = np.load(ROOT / "data/modal/frames_e21_rfi.npz")["times"]
    pos = {str(t): i for i, t in enumerate(new)}
    ij = {str(s): tuple(int(v) for v in x) for s, x in zip(m["ids"], m["ij"])}
    T = [str(m["times"][int(k)]) for k in m["ks"]][::step]
    ks = [pos[t] for t in T if t in pos]
    jobs = [(c, [str(new[k]) for k in c], 10 ** (14.1 / 16), ij, "frames_e21_rfi.npz") for c in (ks[i:i + chunk] for i in range(0, len(ks), chunk))]
    print("vaka", len(ks), "/", len(T), "iş", len(jobs), flush=True)
    res: dict = {}
    for j, r in zip(jobs, ground_chunk.starmap(jobs, return_exceptions=True, wrap_returned_exceptions=False)):
        if isinstance(r, Exception):
            print("HATA", repr(r)[:300]); continue
        res.update({j[1][j[0].index(k)]: v for k, v in pickle.loads(r).items()})
    (ROOT / "experiments/results/exp021_fc.pkl").write_bytes(pickle.dumps(res))
    print("biten", len(res))
