#!/usr/bin/env python3
"""A synthetic series of any size, deterministic from a seed, packed by the product's packer: docs/FIXTURES.md §Large series.

  gen_large_series.py OUT --form bytes --frames N --frame-bytes B [--spread S] [--seed K]
  gen_large_series.py OUT --form htj2k --frames N --size WxH [--channels C] [--bits D] [--noise SIGMA] [--spread S]
      [--seed K] [--jobs J] [--build ingest/.build]

OUT gets `series.sbnd` and `metadata.json`; the loose frames are removed once packed.
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ingest/coded-frames"))
import ingest  # noqa: E402

PACK = ROOT / "target/release/pack-series"
BLOBS = 12


def rng(seed, use, i=0):
    return np.random.default_rng([seed, use, i])


def spread_factor(seed, i, spread):
    """Each frame's own factor in [1 - spread, 1 + spread], the same whichever process draws it."""
    return 1 + spread * (2 * rng(seed, 1, i).random() - 1)


class Synthetic:
    """Frames as the ingest core reads a series: slices through a smooth seeded volume, plus per-frame noise."""

    def __init__(self, a, first=0, n=None):
        self.seed, self.noise, self.spread = a.seed, a.noise, a.spread
        self.w, self.h = a.size
        self.ch, self.stored, self.signed = a.channels, a.bits, False
        self.dtype = np.dtype("u1" if a.bits <= 8 else "u2")
        self.first, self.n, self.total = first, a.frames if n is None else n, a.frames
        self.lo, self.hi, self.offset = 0, (1 << a.bits) - 1, 0
        v = rng(self.seed, 0)
        centre, width, self.tint = v.random((3, BLOBS)), 0.05 + 0.25 * v.random((3, BLOBS)), 0.5 + 0.5 * v.random((BLOBS, self.ch))
        self.centre_z, self.width_z = centre[2], width[2]
        x, y = np.linspace(0, 1, self.w, dtype=np.float32), np.linspace(0, 1, self.h, dtype=np.float32)
        self.gx = np.exp(-((x[None] - centre[0, :, None]) / width[0, :, None]) ** 2).astype(np.float32)
        self.gy = np.exp(-((y[:, None] - centre[1]) / width[1]) ** 2).astype(np.float32)

    def piece(self, a, b):
        p = object.__new__(Synthetic)
        p.__dict__.update(self.__dict__, first=self.first + a, n=b - a)
        return p

    def frame(self, i):
        i += self.first
        z = (i + 0.5) / self.total
        weight = np.exp(-((z - self.centre_z) / self.width_z) ** 2).astype(np.float32)
        field = np.stack([(self.gy * weight * self.tint[:, c]) @ self.gx for c in range(self.ch)], axis=-1)
        px = field / (field.max() or 1) * 0.9 * self.hi
        sigma = self.noise * spread_factor(self.seed, i, self.spread)
        px += sigma * rng(self.seed, 2, i).standard_normal(px.shape, np.float32)
        px = np.clip(np.rint(px), 0, self.hi).astype(self.dtype)
        px.flat[0], px.flat[-1] = 0, self.hi  # the series' range holds without reading every frame first
        return px


def display(a):
    grey = a.channels == 1
    return {"width": a.size[0], "height": a.size[1], "channels": a.channels, "bitsAllocated": 8 if a.bits <= 8 else 16,
            "bitsStored": a.bits, "highBit": a.bits - 1, "signed": False,
            "photometric": "MONOCHROME2" if grey else "RGB", "modality": a.modality}


def write_bytes(a, frames):
    for i in range(a.frames):
        n = round(a.frame_bytes * spread_factor(a.seed, i, a.spread))
        (frames / f"{i:03d}.htj2k").write_bytes(rng(a.seed, 2, i).bytes(n))
    return {"frameCount": a.frames, **display(a), "codec": "htj2k"}


def write_htj2k(a, frames):
    s = Synthetic(a)
    batch = 4 * a.jobs
    for start in range(0, a.frames, batch):
        part = s.piece(start, min(start + batch, a.frames))
        for i, data in ingest.coded(a.build, part, part.n, "htj2k", a.jobs):
            (frames / f"{start + i:03d}.htj2k").write_bytes(data)
    return ingest.metadata(s, display(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--form", choices=("bytes", "htj2k"), required=True)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--spread", type=float, default=0.0, help="each frame's size (bytes) or noise (htj2k) within ± this share")
    ap.add_argument("--frame-bytes", type=int, help="bytes: each frame's mean length")
    ap.add_argument("--size", type=lambda v: tuple(map(int, v.split("x"))), default=(512, 512), help="htj2k: WxH")
    ap.add_argument("--channels", type=int, choices=(1, 3), default=1)
    ap.add_argument("--bits", type=int, default=10)
    ap.add_argument("--noise", type=float, default=2.0, help="htj2k: the noise's sigma in sample values")
    ap.add_argument("--modality", default="OT")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--build", type=Path, default=ROOT / "ingest/.build")
    a = ap.parse_args()
    if a.form == "bytes" and not a.frame_bytes:
        ap.error("--form bytes needs --frame-bytes")
    if not 0 <= a.spread < 1:
        ap.error("--spread is a share in [0, 1)")
    if a.channels == 3 and a.bits != 8:
        ap.error("RGB is 8 bits, as the ingest takes it")
    if not PACK.exists():
        sys.exit(f"no {PACK}: cargo build --release -p pack-series")
    frames = a.out / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    t = time.monotonic()
    meta = (write_bytes if a.form == "bytes" else write_htj2k)(a, frames)
    keys = ("frame_bytes",) if a.form == "bytes" else ("size", "noise")
    meta["synthetic"] = {k: getattr(a, k) for k in ("form", "seed", "spread", *keys)}
    (a.out / "metadata.json").write_text(json.dumps(meta, indent=1) + "\n")
    subprocess.run([PACK, "--metadata", a.out / "metadata.json", "--frames", frames, "--output", a.out / "series.sbnd"], check=True)
    coded = sum(f.stat().st_size for f in frames.iterdir() if f.suffix == ".htj2k")
    shutil.rmtree(frames)
    print(f"{a.out / 'series.sbnd'}: {a.frames} frames, {coded} B coded, {(a.out / 'series.sbnd').stat().st_size} B bundle, "
          f"{time.monotonic() - t:.0f} s")


if __name__ == "__main__":
    main()
