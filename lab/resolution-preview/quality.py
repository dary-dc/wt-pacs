#!/usr/bin/env python3
"""Each first picture against the whole frame, both scaled onto the same canvas: R, the resolution preview (ll.py's
clamped 5/3 low band, which client/decode/level.test.mjs shows the product's decoder equals), where the page uses it;
V, the AV1 view decoded by dav1d at its own depth and brought back to the stored depth; S, level 2 stretched (dbts_b1
on the desktop, lab only). Two placements, each applied alike to the picture and the whole frame: P, the painter's
bilinear at pixel centres without mipmaps; M, an area average. Per frame: PSNR over all samples and in the header
window, SSIM, MS-SSIM and the noise rule's e_N / sigma; V also at full size.
docs/client/evidence/preview-vs-preview.md §4

    lab/av1/.venv/bin/python lab/resolution-preview/quality.py lab/av1/data/dbts_b1 SERIES [--canvas 1080x2100 1920x1080]
      SERIES holds the view ID-q8-g8[-cut].sbnd with its metadata, as scripts/demo-series.sh makes them
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "av1"))
sys.path.insert(0, str(HERE.parent / "av1/decode/resolution-level"))
sys.path.insert(0, str(HERE.parent / "av1/metrics"))
sys.path.insert(0, str(HERE.parent / "av1/profiles"))
sys.path.insert(0, str(ROOT / "scripts"))
from ll import low_band  # noqa: E402
from quality import noise_band, psnr, sigma, ssim  # noqa: E402
from size import Set, read_y4m  # noqa: E402
from voi import display_windows, window_codes  # noqa: E402

BUILD = ROOT / "ingest/.build"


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


def area_weights(n, m):
    """m x n: each destination cell the mean of the source span it covers, fractional samples weighted by overlap."""
    edges = np.arange(m + 1) * (n / m)
    lo, hi = edges[:-1, None], edges[1:, None]
    k = np.arange(n)[None, :]
    overlap = np.clip(np.minimum(hi, k + 1) - np.maximum(lo, k), 0, None)
    return overlap / overlap.sum(1, keepdims=True)


def averaged(a, w, h):
    """`a` drawn into w x h by area averaging: what mipmaps or an area filter would show."""
    return area_weights(a.shape[0], h) @ a.astype(np.float64) @ area_weights(a.shape[1], w).T


PLACEMENTS = {"P": placed, "M": averaged}


def view_frames(series, name):
    """The view's frames decoded by dav1d on one thread, and the view's metadata."""
    sbnd = next(series.glob(f"{name}-q8-g8*.sbnd"))
    meta = json.loads((series / f"{sbnd.stem}.metadata.json").read_text())
    b = sbnd.read_bytes()
    n = int.from_bytes(b[12:16], "little")
    at = lambda i, k, size: int.from_bytes(b[16 + 12 * i + k:16 + 12 * i + k + size], "little")  # noqa: E731
    with tempfile.TemporaryDirectory() as t:
        obu, y4m = Path(t) / "view.obu", Path(t) / "view.y4m"
        # Each entry is docs/av1/payload-format.md §Payload with n = 1 and split 0: a 16-byte header and one length, then the temporal unit.
        entries = [b[at(i, 0, 8):at(i, 0, 8) + at(i, 8, 4)] for i in range(n)]
        assert all(e[3] == 0 and int.from_bytes(e[12:16], "little") == 1 for e in entries), "split 0, one frame an entry"
        obu.write_bytes(b"".join(e[20:] for e in entries))
        subprocess.run([BUILD / "dav1d/bin/dav1d", "-q", "--threads", "1", "-i", obu, "-o", y4m, "--demuxer", "section5"],
                       check=True, capture_output=True, env={"LD_LIBRARY_PATH": str(BUILD / "dav1d/lib")})
        return [f[..., 0] for f in read_y4m(y4m)], meta


def window_table(s, peak):
    """The quality study's window (lab/av1/metrics): the codes of the first header window by stored value; None without one."""
    d = display_windows(ROOT / "lab/av1/data.json", s.name, HERE.parent / "av1/data")
    return window_codes(d["windows"][0], d["rescale"], peak) if d["windows"] else None


def in_window(whole, table):
    """Samples whose code under that window is strictly between 0 and 255."""
    if table is None:
        return None
    c = table[np.clip(np.rint(whole).astype(np.int64), 0, len(table) - 1)]
    return (c > 0) & (c < 255)


def scores(arm, whole, peak, inside):
    d = arm - whole
    x, y = np.rint(whole), np.rint(arm)
    single, multi = ssim(x, y, peak)
    row = {"psnr": psnr(float(np.mean(d * d)), peak), "ssim": single, "msssim": multi}
    s = sigma(x.astype(np.int64))
    if s:  # an enlarged picture can read no noise at all: the rule gives no reading there
        row["eN_sigma"] = noise_band(d) / s
    if inside is not None and inside.any():
        row["psnr_in"] = psnr(float(np.mean(d[inside] ** 2)), peak)
    return row


def summary(rows):
    keys = sorted({k for r in rows for k in r})
    return {f"{k}_{name}": round(float(fn([r[k] for r in rows if k in r])), 4) for k in keys
            for name, fn in (("min", np.min), ("median", np.median), ("max", np.max))}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("set", type=Path)
    p.add_argument("series", type=Path)
    p.add_argument("--canvas", nargs="+", default=["1080x2100", "1920x1080"])
    a = p.parse_args()
    s = Set(a.set)
    peak = (1 << s.stored) - 1
    table = window_table(s, peak)
    views, vmeta = view_frames(a.series, s.name)
    lossy = vmeta.get("lossy") or {}
    shift = lossy.get("bitsStored", s.stored) - lossy.get("depth", s.stored)  # a depth cut keeps the top bits: client/decode/depth-cut.js
    back = lambda i: np.clip(views[i].astype(np.float64) * (1 << shift), 0, peak)  # noqa: E731
    full = [scores(back(i), s.frame(i)[..., 0].astype(np.float64), peak, in_window(s.frame(i)[..., 0], table)) for i in range(s.n)]
    print(json.dumps({"set": s.name, "picture": "V", "placement": "full size", "frames": s.n, "cutShift": shift, **summary(full)}), flush=True)
    for canvas in a.canvas:
        cw, ch = map(int, canvas.split("x"))
        shrink = max(s.w / cw, s.h / ch)
        w, h = round(s.w / shrink), round(s.h / shrink)
        for place, fn in PLACEMENTS.items():
            rows = {"V": [], "R": [], "S": []}
            for i in range(s.n):
                f = s.frame(i)[..., 0]
                whole = fn(f, w, h)
                inside = in_window(whole, table)
                rows["V"].append(scores(fn(back(i), w, h), whole, peak, inside))
                if shrink >= 2:
                    rows["R"].append(scores(fn(np.clip(low_band(f, 1), 0, peak), w, h), whole, peak, inside))
                if s.name == "dbts_b1" and canvas == "1920x1080":
                    rows["S"].append(scores(fn(np.clip(low_band(f, 2), 0, peak), w, h), whole, peak, inside))
            for arm, r in rows.items():
                if r:
                    print(json.dumps({"set": s.name, "canvas": canvas, "placed": [w, h], "shrink": round(shrink, 3), "picture": arm,
                                      "placement": place, "frames": len(r), **summary(r)}), flush=True)


if __name__ == "__main__":
    main()
