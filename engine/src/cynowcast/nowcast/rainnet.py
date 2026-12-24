"""RainNet v1.0 (Ayzel ve ark. 2020, DWD ön-eğitimli) — torch'a aktarılmış hâli.

Ağırlıklar: Zenodo 3630429 `rainnet_weights.h5` (Keras). Conv çekirdekleri HWIO → OIHW,
katman sırası Keras adlarındaki sayı ekiyle. Girdi: son 4 kare, birim mm/5 dk, log(x + 0.01).
torch isteğe bağlıdır: yalnızca bu modül içe aktarıldığında gerekir (EXP-010).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

WEIGHTS_URL = "https://zenodo.org/api/records/3630429/files/rainnet_weights.h5/content"


def _net():
    import torch
    import torch.nn as nn

    class RainNet(nn.Module):
        def __init__(self, cin=4):
            super().__init__()
            blk = lambda i, o: nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.ReLU(),
                                             nn.Conv2d(o, o, 3, padding=1), nn.ReLU())
            self.e1, self.e2, self.e3, self.e4, self.e5 = blk(cin, 64), blk(64, 128), blk(128, 256), blk(256, 512), blk(512, 1024)
            self.d6, self.d7, self.d8, self.d9 = blk(1536, 512), blk(768, 256), blk(384, 128), blk(192, 64)
            self.c9 = nn.Sequential(nn.Conv2d(64, 2, 3, padding=1), nn.ReLU(), nn.Conv2d(2, 1, 1))
            self.p, self.u = nn.MaxPool2d(2), nn.Upsample(scale_factor=2)

        def forward(self, x):
            c1 = self.e1(x); c2 = self.e2(self.p(c1)); c3 = self.e3(self.p(c2)); c4 = self.e4(self.p(c3)); c5 = self.e5(self.p(c4))
            u = self.d6(torch.cat([self.u(c5), c4], 1)); u = self.d7(torch.cat([self.u(u), c3], 1))
            u = self.d8(torch.cat([self.u(u), c2], 1)); u = self.d9(torch.cat([self.u(u), c1], 1))
            return self.c9(u)

    return RainNet()


def load(weights: Path, device: str = "cpu"):
    import h5py
    import torch
    import torch.nn as nn

    net = _net()
    with h5py.File(weights, "r") as h:
        g = h["model_weights"] if "model_weights" in h else h
        convs: list[str] = []
        g.visititems(lambda name, obj: convs.append(name) if isinstance(obj, h5py.Dataset) and "kernel" in name else None)
        num = lambda s: int(s.split("/")[0].split("_")[-1]) if s.split("/")[0].split("_")[-1].isdigit() else 0
        convs.sort(key=num)
        tconvs = [m for m in net.modules() if isinstance(m, nn.Conv2d)]
        assert len(convs) == len(tconvs), (len(convs), len(tconvs))
        for kname, m in zip(convs, tconvs):
            k = np.array(g[kname])
            assert k.shape[::-1][:2] == (m.out_channels, m.in_channels), (kname, k.shape)
            m.weight.data = torch.tensor(k).permute(3, 2, 0, 1).contiguous()
            m.bias.data = torch.tensor(np.array(g[kname.replace("kernel", "bias")]))
    return net.to(device).eval()


def coarsen(a: np.ndarray, f: int) -> np.ndarray:
    """(..., ny, nx) → (..., ny/f, nx/f) nanmean."""
    if f == 1:
        return a
    s = a.reshape(a.shape[:-2] + (a.shape[-2] // f, f, a.shape[-1] // f, f))
    with np.errstate(invalid="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            return np.nanmean(s, axis=(-3, -1))


def predict(net, hist_mmh: np.ndarray, n_lead: int, scale: int = 1, device: str = "cpu") -> np.ndarray:
    """hist_mmh (4, ny, nx) mm/h (NaN = 0) → (n_lead, ny, nx) mm/h, özyinelemeli.

    scale=2: 2 km'de çalıştırılır (bizim 9.3 dk kadansımızda piksel kayması DWD'nin 1 km / 5 dk
    eğitimine yakın olur, ayrıca 4× ucuz), sonuç 1 km'ye en-yakın-komşu ile geri açılır.
    """
    import torch

    h = coarsen(np.nan_to_num(hist_mmh, nan=0.0), scale)
    x = torch.tensor(np.log(h / 12 + 0.01)[None].astype(np.float32), device=device)
    outs = []
    with torch.inference_mode():
        for _ in range(n_lead):
            y = net(x)
            outs.append(y)
            x = torch.cat([x[:, 1:], y], 1)
    o = np.clip((np.exp(torch.cat(outs, 1)[0].float().cpu().numpy()) - 0.01) * 12, 0, None)
    if scale > 1:
        o = np.repeat(np.repeat(o, scale, -2), scale, -1)
    return o.astype(np.float32)
