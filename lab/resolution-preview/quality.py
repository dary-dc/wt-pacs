#!/usr/bin/env python3
"""A resolution preview against the whole frame, each scaled onto the same canvas as the painter places it (bilinear at
pixel centres, gl.LINEAR without mipmaps): PSNR, SSIM, MS-SSIM and the noise rule's e_N / sigma per frame, on the
canvases where the page uses the level (client/README.md §Deliveries, *Deliveries, timed*). The level picture is
ll.py's clamped 5/3 low band, which client/decode/level.test.mjs shows the product's decoder equals.

    lab/av1/.venv/bin/python lab/resolution-preview/quality.py lab/av1/data/dbts_b1 [--level 1] [--canvas 1080x2100 ...]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "av1"))
sys.path.insert(0, str(HERE.parent / "av1/decode/resolution-level"))
sys.path.insert(0, str(HERE.parent / "av1/metrics"))
from ll import low_band  # noqa: E402
from quality import noise_band, psnr, sigma, ssim  # noqa: E402
from size import Set  # noqa: E402


def placed(a, w, h):
    """`a` drawn into w x h by bilinear sampling at each destination pixel's centre, edges clamped."""
    sy, sx = a.shape[0] / h, a.shape[1] / w
    y = np.clip((np.arange(h) + 0.5) * sy - 0.5, 0, a.shape[0] - 1)
    x = np.clip((np.arange(w) + 0.5) * sx - 0.5, 0, a.shape[1] - 1)
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    y1, x1 = np.minimum(y0 + 1, a.shape[0] - 1), np.minimum(x0 + 1, a.shape[1] - 1)
    fy, fx = (y - y0)[:, None], (x - x0)[None, :]
    a = a.astype(np.float64)
    top = a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx
    bottom = a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx
    return top * (1 - fy) + bottom * fy


def main():
    p = argparse.ArgumentParser()
    p.add_argument("set", type=Path)
    p.add_argument("--level", type=int, default=1)
    p.add_argument("--canvas", nargs="+", default=["1080x2100", "1920x1080"])
    a = p.parse_args()
    s = Set(a.set)
    peak = (1 << s.stored) - 1
    for canvas in a.canvas:
        cw, ch = map(int, canvas.split("x"))
        shrink = max(s.w / cw, s.h / ch)
        if 2 ** a.level > shrink:
            print(json.dumps({"set": s.name, "canvas": canvas, "shrink": round(shrink, 3), "level": 0, "note": "the level is not used here"}))
            continue
        k = 1 / shrink
        w, h = round(s.w * k), round(s.h * k)
        rows = []
        for i in range(s.n):
            f = s.frame(i)[..., 0]
            whole = placed(f, w, h)
            level = placed(np.clip(low_band(f, a.level), 0, peak), w, h)
            d = level - whole
            # The painter's texture holds integers; the metrics take the placed pictures rounded as a canvas would hold them at this depth.
            x, y = np.rint(whole), np.rint(level)
            single, multi = ssim(x, y, peak)
            rows.append({"psnr": psnr(float(np.mean(d * d)), peak), "ssim": single, "msssim": multi, "eN_sigma": noise_band(d) / sigma(np.rint(whole).astype(np.int64))})
        pick = lambda key, fn: round(float(fn([r[key] for r in rows])), 4)  # noqa: E731
        print(json.dumps({"set": s.name, "canvas": canvas, "placed": [w, h], "shrink": round(shrink, 3), "level": a.level, "frames": s.n,
                          **{f"{key}_{name}": pick(key, fn) for key in ("psnr", "ssim", "msssim", "eN_sigma") for name, fn in (("min", np.min), ("median", np.median), ("max", np.max))}}))


if __name__ == "__main__":
    main()
