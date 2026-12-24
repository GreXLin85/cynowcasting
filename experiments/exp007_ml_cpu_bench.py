"""CPU timing of nowcasting architectures with RANDOM weights (no pretrained download).
Measures forward time and peak RSS for 256x256 inputs on this machine."""
import resource
import sys
import time

import torch
import torch.nn as nn

torch.set_num_threads(6)


def peak_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


class RainNet(nn.Module):
    """Faithful torch port of hydrogo/rainnet rainnet.py (Keras), 31.4M params."""

    def __init__(self, cin=4):
        super().__init__()

        def blk(i, o):
            return nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.ReLU(), nn.Conv2d(o, o, 3, padding=1), nn.ReLU())

        self.e1, self.e2, self.e3, self.e4, self.e5 = blk(cin, 64), blk(64, 128), blk(128, 256), blk(256, 512), blk(512, 1024)
        self.d6, self.d7, self.d8, self.d9 = blk(1024 + 512, 512), blk(512 + 256, 256), blk(256 + 128, 128), blk(128 + 64, 64)
        self.c9 = nn.Sequential(nn.Conv2d(64, 2, 3, padding=1), nn.ReLU(), nn.Conv2d(2, 1, 1))
        self.p = nn.MaxPool2d(2)
        self.u = nn.Upsample(scale_factor=2)

    def forward(self, x):
        c1 = self.e1(x); c2 = self.e2(self.p(c1)); c3 = self.e3(self.p(c2)); c4 = self.e4(self.p(c3)); c5 = self.e5(self.p(c4))
        u = self.d6(torch.cat([self.u(c5), c4], 1)); u = self.d7(torch.cat([self.u(u), c3], 1))
        u = self.d8(torch.cat([self.u(u), c2], 1)); u = self.d9(torch.cat([self.u(u), c1], 1))
        return self.c9(u)


class TinyUNet(nn.Module):
    """Small UNet (~0.5M params) as a 'train-it-yourself on CPU' candidate."""

    def __init__(self, cin=4, cout=12, w=16):
        super().__init__()

        def blk(i, o):
            return nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(), nn.Conv2d(o, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU())

        self.e1, self.e2, self.e3, self.e4 = blk(cin, w), blk(w, 2 * w), blk(2 * w, 4 * w), blk(4 * w, 8 * w)
        self.d3, self.d2, self.d1 = blk(12 * w, 4 * w), blk(6 * w, 2 * w), blk(3 * w, w)
        self.out = nn.Conv2d(w, cout, 1)
        self.p = nn.MaxPool2d(2)
        self.u = nn.Upsample(scale_factor=2, mode="bilinear")

    def forward(self, x):
        a = self.e1(x); b = self.e2(self.p(a)); c = self.e3(self.p(b)); d = self.e4(self.p(c))
        c = self.d3(torch.cat([self.u(d), c], 1)); b = self.d2(torch.cat([self.u(c), b], 1)); a = self.d1(torch.cat([self.u(b), a], 1))
        return self.out(a)


def nparams(m):
    return sum(p.numel() for p in m.parameters()) / 1e6


def bench(name, m, x, reps=3):
    m.eval()
    with torch.inference_mode():
        m(x)
        t = time.perf_counter()
        for _ in range(reps):
            m(x)
        dt = (time.perf_counter() - t) / reps
    print(f"{name}: params={nparams(m):.2f}M fwd={dt:.3f}s peakRSS={peak_mb():.0f}MB", flush=True)
    return dt


def train_step_time(m, x, y, reps=3):
    m.train()
    opt = torch.optim.Adam(m.parameters(), 1e-3)
    t = time.perf_counter()
    for _ in range(reps):
        opt.zero_grad(); loss = nn.functional.l1_loss(m(x), y); loss.backward(); opt.step()
    return (time.perf_counter() - t) / reps


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "rainnet":
        dt = bench("RainNet 256x256 (1 step=5min)", RainNet(), torch.randn(1, 4, 256, 256))
        print(f"  -> 12 recursive steps (60 min) ~ {12 * dt:.1f}s")
    elif which == "tiny":
        m = TinyUNet()
        bench("TinyUNet 256x256 (12 outputs)", m, torch.randn(1, 4, 256, 256))
        st = train_step_time(m, torch.randn(8, 4, 128, 128), torch.randn(8, 12, 128, 128))
        print(f"  TinyUNet train step batch=8 128x128: {st:.3f}s  peakRSS={peak_mb():.0f}MB")
    elif which == "dgmr":
        from dgmr import DGMR
        m = DGMR(forecast_steps=18, input_channels=1, output_shape=256, latent_channels=768, context_channels=384, num_samples=1)
        g = m.generator
        x = torch.randn(1, 4, 1, 256, 256)
        g.eval()
        with torch.inference_mode():
            t = time.perf_counter(); g(x); dt = time.perf_counter() - t
        print(f"DGMR generator 256x256x18: params={nparams(g):.1f}M one-sample={dt:.1f}s peakRSS={peak_mb():.0f}MB")
