#!/usr/bin/env python3
"""Codes a fetched RGB set as forms a (4:2:0), b (4:4:4) and g (its luma as today's grey view) at each Q, decodes each
stream with dav1d, and writes (with form a's subsampling alone, uncoded, as "a-uncoded") one JSON row a frame: bytes, PSNR and SSIM on R, G, B, inside the colour region, on thin
marks. lab/av1/colour-view/protocol.md holds the definitions and the rule.

usage: forms.py BUILD SET_DIR WORK ROWS.jsonl [--q 8 16 24] [--g 1]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "ingest/coded-frames"))
import ingest  # noqa: E402

FORMS = ("a", "b", "g")
COLOURED = 2
REGION_MIN = 256
THIN_ERROR = 16


def ycbcr(rgb):
    r, g, b = (rgb[..., i].astype(np.float64) for i in range(3))
    y = .299 * r + .587 * g + .114 * b
    cb = 128 - .168736 * r - .331264 * g + .5 * b
    cr = 128 + .5 * r - .418688 * g - .081312 * b
    return [np.clip(np.rint(p), 0, 255).astype(np.uint8) for p in (y, cb, cr)]


def rgb(y, cb, cr):
    y, cb, cr = (p.astype(np.float64) for p in (y, cb, cr))
    r = y + 1.402 * (cr - 128)
    g = y - .344136 * (cb - 128) - .714136 * (cr - 128)
    b = y + 1.772 * (cb - 128)
    return np.clip(np.rint(np.stack([r, g, b], -1)), 0, 255).astype(np.uint8)


def half(p):
    h, w = p.shape
    q = np.pad(p.astype(np.float64), ((0, h % 2), (0, w % 2)), mode="edge")
    return np.rint((q[0::2, 0::2] + q[1::2, 0::2] + q[0::2, 1::2] + q[1::2, 1::2]) / 4).astype(np.uint8)


def double(p, h, w):
    return p.repeat(2, 0).repeat(2, 1)[:h, :w]


def planes(form, frame):
    y, cb, cr = ycbcr(frame)
    if form == "b":
        return [y, cb, cr]
    if form == "a":
        return [y, half(cb), half(cr)]
    neutral = np.full_like(half(cb), 128)
    return [y, neutral, neutral]


def y4m(path, form, frames, w, h):
    tag = "C444" if form == "b" else "C420jpeg"
    with open(path, "wb") as f:
        f.write(f"YUV4MPEG2 W{w} H{h} F30:1 Ip A1:1 {tag} XCOLORRANGE=FULL\n".encode())
        for fr in frames:
            f.write(b"FRAME\n")
            for p in planes(form, fr):
                f.write(p.tobytes())


def encode_args(form, q, g):
    args = ingest.lossy_args(q, g, 8)
    args.remove("--monochrome")
    args.remove("--profile=0")
    if form == "g":
        return args + ["--monochrome", "--profile=0"]
    colour = ["--color-primaries=bt601", "--transfer-characteristics=bt601", "--matrix-coefficients=bt601"]
    return args + colour + [f"--profile={1 if form == 'b' else 0}"]


def ivf_frames(path):
    data = path.read_bytes()
    sizes, at = [], 32
    while at < len(data):
        n = int.from_bytes(data[at:at + 4], "little")
        sizes.append(n)
        at += 12 + n
    return sizes


def decoded(path, form, w, h, count):
    out = subprocess.run([str(BUILD / "dav1d/bin/dav1d"), "-q", "-i", str(path), "-o", "-", "--muxer", "yuv"],
                         check=True, capture_output=True).stdout
    cw, ch = ((w, h) if form == "b" else ((w + 1) // 2, (h + 1) // 2))
    luma_only = form == "g" and len(out) == w * h * count
    per = w * h if luma_only else w * h + 2 * cw * ch
    assert len(out) == per * count, (path, len(out), per * count)
    frames = []
    for i in range(count):
        b = out[i * per:(i + 1) * per]
        y = np.frombuffer(b[:w * h], np.uint8).reshape(h, w)
        if form == "g":
            frames.append(y)
            continue
        cb = np.frombuffer(b[w * h:w * h + cw * ch], np.uint8).reshape(ch, cw)
        cr = np.frombuffer(b[w * h + cw * ch:], np.uint8).reshape(ch, cw)
        if form == "a":
            cb, cr = double(cb, h, w), double(cr, h, w)
        frames.append(rgb(y, cb, cr))
    return frames


def psnr(a, b):
    mse = np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2)
    return float("inf") if mse == 0 else float(10 * np.log10(255 ** 2 / mse))


def ssim(a, b):
    a, b = a.astype(np.float64), b.astype(np.float64)
    f = lambda x: ndimage.gaussian_filter(x, 1.5, truncate=3.5)  # noqa: E731
    ma, mb = f(a), f(b)
    va, vb, cov = f(a * a) - ma * ma, f(b * b) - mb * mb, f(a * b) - ma * mb
    c1, c2 = (.01 * 255) ** 2, (.03 * 255) ** 2
    return float(np.mean((2 * ma * mb + c1) * (2 * cov + c2) / ((ma * ma + mb * mb + c1) * (va + vb + c2))))


def masks(frame):
    _, cb, cr = (p.astype(np.float64) for p in ycbcr(frame))
    r, g, b = (frame[..., i].astype(np.float64) for i in range(3))
    chroma = np.maximum(np.abs(-.1687 * r - .3313 * g + .5 * b), np.abs(.5 * r - .4187 * g - .0813 * b))
    coloured = chroma > COLOURED
    labels, n = ndimage.label(coloured, structure=np.ones((3, 3)))
    region = np.zeros_like(coloured)
    sizes = ndimage.sum(coloured, labels, range(1, n + 1))
    for k, box in enumerate(ndimage.find_objects(labels)):
        if sizes[k] >= REGION_MIN:
            region[box] = True
    thin = coloured & ~ndimage.binary_opening(coloured, structure=np.ones((3, 3)))
    return coloured, region, thin


def score(orig, dec, form):
    if form == "g":
        y = ycbcr(orig)[0]
        return dict(psnr_y=psnr(y, dec), ssim_y=ssim(y, dec))
    coloured, region, thin = masks(orig)
    row = {f"psnr_{c}": psnr(orig[..., i], dec[..., i]) for i, c in enumerate("rgb")}
    row.update({f"ssim_{c}": ssim(orig[..., i], dec[..., i]) for i, c in enumerate("rgb")})
    row["coloured_share"] = float(coloured.mean())
    row["region_share"] = float(region.mean())
    if region.any():
        row.update({f"region_psnr_{c}": psnr(orig[..., i][region], dec[..., i][region]) for i, c in enumerate("rgb")})
    row["thin_pixels"] = int(thin.sum())
    if thin.any():
        err = np.abs(orig[thin].astype(int) - dec[thin].astype(int)).max(axis=1)
        row.update(thin_max=int(err.max()), thin_p99=float(np.percentile(err, 99)),
                   thin_over16=float((err > THIN_ERROR).mean()))
    return row


def main():
    global BUILD
    ap = argparse.ArgumentParser()
    ap.add_argument("build", type=Path)
    ap.add_argument("set_dir", type=Path)
    ap.add_argument("work", type=Path)
    ap.add_argument("rows", type=Path)
    ap.add_argument("--q", type=int, nargs="+", default=[8, 16, 24])
    ap.add_argument("--g", type=int, default=1)
    a = ap.parse_args()
    BUILD = a.build
    meta = json.loads((a.set_dir / "metadata.json").read_text())
    w, h, n = meta["width"], meta["height"], meta["frameCount"]
    frames = [np.fromfile(a.set_dir / f"{i:03d}.raw", np.uint8).reshape(h, w, 3) for i in range(n)]
    a.work.mkdir(parents=True, exist_ok=True)
    name = a.set_dir.name
    with open(a.rows, "a") as out:
        for form in FORMS:
            src = a.work / f"{name}-{form}.y4m"
            y4m(src, form, frames, w, h)
            for q in a.q:
                ivf = a.work / f"{name}-{form}-q{q}-g{a.g}.ivf"
                subprocess.run([str(BUILD / "aom-3.15.1/bin/aomenc"), *encode_args(form, q, a.g), "-o", str(ivf), str(src)],
                               check=True, capture_output=True)
                sizes = ivf_frames(ivf)
                for i, (orig, dec) in enumerate(zip(frames, decoded(ivf, form, w, h, n))):
                    row = dict(set=name, form=form, q=q, g=a.g, frame=i, w=w, h=h, bytes=sizes[i], **score(orig, dec, form))
                    out.write(json.dumps(row) + "\n")
                out.flush()
                print(name, form, q, sum(sizes), file=sys.stderr)
            src.unlink()
        for i, orig in enumerate(frames):
            y, cb, cr = ycbcr(orig)
            alone = rgb(y, double(half(cb), h, w), double(half(cr), h, w))
            out.write(json.dumps(dict(set=name, form="a-uncoded", frame=i, w=w, h=h, **score(orig, alone, "a"))) + "\n")


if __name__ == "__main__":
    main()
