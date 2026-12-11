#!/usr/bin/env python3
"""What a group of one costs the optimal-quality view of an ultrasound cine: docs/av1/groups.md, its last section.

Each cell codes one series as the ingest does (`ingest.lossy`'s loop, `ingest.lossy_args`), one group per aomenc run,
and appends a JSON row: bytes, keyframe and inter bytes apart, keyframe positions, encode CPU, PSNR and SSIM per frame.

usage: bytes.py DATA BUILD ROWS SET:G:Q [SET:G:Q ...]   (run.sh orders the cells)
"""
import json
import os
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "ingest/coded-frames"))
import ingest  # noqa: E402

OBU_FRAME_HEADER, OBU_FRAME = 3, 6


def leb128(b, pos):
    value, shift = 0, 0
    while True:
        byte = b[pos]
        value |= (byte & 0x7F) << shift
        pos += 1
        shift += 7
        if not byte & 0x80:
            return value, pos


def frame_type(unit):
    """The first frame header's frame_type in a temporal unit: 0 KEY, 1 INTER, 2 INTRA_ONLY, 3 SWITCH; None if shown existing.
    Assumes reduced_still_picture_header 0, which aomenc writes for a sequence of more than one frame."""
    pos = 0
    while pos < len(unit):
        header = unit[pos]
        kind, extension = (header >> 3) & 0xF, (header >> 2) & 1
        pos += 1 + extension
        size, pos = leb128(unit, pos)
        if kind in (OBU_FRAME_HEADER, OBU_FRAME):
            first = unit[pos]
            return None if first >> 7 else (first >> 5) & 3
        pos += size
    raise ValueError("no frame header in the unit")


def gaussian(sigma=1.5, radius=5):
    x = np.arange(-radius, radius + 1)
    k = np.exp(-x ** 2 / (2 * sigma ** 2))
    return k / k.sum()


def blur(a, k):
    a = np.apply_along_axis(lambda r: np.convolve(r, k, mode="valid"), 1, a)
    return np.apply_along_axis(lambda c: np.convolve(c, k, mode="valid"), 0, a)


def ssim(x, y, peak):
    """Wang et al. 2004's SSIM: an 11-tap Gaussian of sigma 1.5, K1 0.01, K2 0.03, the valid region's mean."""
    k, x, y = gaussian(), x.astype(np.float64), y.astype(np.float64)
    c1, c2 = (0.01 * peak) ** 2, (0.03 * peak) ** 2
    mx, my = blur(x, k), blur(y, k)
    vx, vy, cxy = blur(x * x, k) - mx * mx, blur(y * y, k) - my * my, blur(x * y, k) - mx * my
    return float(np.mean((2 * mx * my + c1) * (2 * cxy + c2) / ((mx * mx + my * my + c1) * (vx + vy + c2))))


def psnr(x, y, peak):
    mse = np.mean((x.astype(np.float64) - y) ** 2)
    return float("inf") if mse == 0 else float(10 * np.log10(peak * peak / mse))


def load(data, name):
    meta = json.loads((data / name / "metadata.json").read_text())
    if meta["channels"] != 1 or meta["bitsStored"] > 8:
        raise SystemExit(f"{name}: the cells take 8-bit grey only")
    h, w = meta["height"], meta["width"]
    return [np.fromfile(data / name / f"{i:03d}.raw", np.uint8).reshape(h, w) for i in range(meta["frameCount"])]


def cpu_of_children():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def cell(build, frames, g, q, measure):
    """The series coded in groups of g at cq-level q, as ingest.lossy codes it; its units, CPU, and per-frame quality."""
    aomenc, aomdec = build / f"aom-{ingest.AOM}/bin/aomenc", build / f"aom-{ingest.AOM}/bin/aomdec"
    h, w = frames[0].shape
    units, cpu, quality = [], 0.0, []
    with tempfile.TemporaryDirectory() as tmp:
        y4m, ivf, yuv = Path(tmp) / "in.y4m", Path(tmp) / "out.ivf", Path(tmp) / "out.yuv"
        for k in range(0, len(frames), g):
            group = frames[k:k + g]
            ingest.write_y4m(y4m, [f[..., None] for f in group], 8, "400")
            before = cpu_of_children()
            subprocess.run([aomenc, "-q", "-o", ivf, f"--limit={len(group)}", *ingest.lossy_args(q, g, 8), y4m],
                           check=True, capture_output=True)
            cpu += cpu_of_children() - before
            got = ingest.ivf_units(ivf)
            if len(got) != len(group):
                raise SystemExit(f"frames {k}-: {len(got)} units for {len(group)} frames")
            units += got
            if measure:
                subprocess.run([aomdec, "--rawvideo", "-o", yuv, ivf], check=True, capture_output=True)
                raw = np.fromfile(yuv, np.uint8)
                plane = raw.size // len(group)
                for j, src in enumerate(group):
                    out = raw[j * plane:j * plane + h * w].reshape(h, w)
                    quality.append((psnr(src, out, 255), ssim(src, out, 255)))
    return units, cpu, quality


def main():
    data, build, rows = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    cache = {}
    for spec in sys.argv[4:]:
        name, g, q, repeat = spec.split(":")
        g, q = int(g), int(q)
        frames = cache.setdefault(name, load(data, name))
        start = time.time()
        units, cpu, quality = cell(build, frames, g, q, measure=repeat == "0")
        sizes, types = [len(u) for u in units], [frame_type(u) for u in units]
        row = dict(set=name, n=len(frames), width=frames[0].shape[1], height=frames[0].shape[0], g=g, q=q,
                   repeat=int(repeat), bytes=sum(sizes), key_bytes=sum(s for s, t in zip(sizes, types) if t == 0),
                   keyframes=[i for i, t in enumerate(types) if t == 0], types=sorted(set(types), key=str),
                   frame_bytes=sizes, encode_cpu_s=round(cpu, 3), wall_s=round(time.time() - start, 3),
                   load=os.getloadavg()[0])
        if quality:
            row["psnr"] = [round(p, 4) for p, _ in quality]
            row["ssim"] = [round(s, 6) for _, s in quality]
        with open(rows, "a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(name, g, q, repeat, row["bytes"], row["encode_cpu_s"], flush=True)


if __name__ == "__main__":
    main()
