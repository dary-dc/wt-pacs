#!/usr/bin/env python3
"""A synthetic 12-bit grey series for lab/release-whole/run.mjs: smooth structure plus noise, coded lossless by
ojph_compress with the ingest's HTJ2K arguments, its digests as the ingest takes them, bundled by pack-series.

usage: fixture.py OUT OJPH_COMPRESS PACK_SERIES [--frames 64] [--size 1024] [--seed 7]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import xxhash

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ingest/coded-frames"))
from ingest import HTJ2K_ARGS, frame_digest  # noqa: E402


def frame(rng, size, i):
    y, x = np.mgrid[0:size, 0:size] / size
    body = 1800 + 900 * np.sin(6 * x + i / 7) * np.cos(5 * y - i / 11)
    return np.clip(body + rng.normal(0, 24, (size, size)), 0, 4095).astype("<u2")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("ojph", type=Path)
    ap.add_argument("pack", type=Path)
    ap.add_argument("--frames", type=int, default=64)
    ap.add_argument("--size", type=int, default=1024)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    coded = a.out / "coded"
    coded.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    digests, sizes = [], []
    for i in range(a.frames):
        px = frame(rng, a.size, i)
        pgm = coded / f"{i:03d}.pgm"
        pgm.write_bytes(b"P5\n%d %d\n4095\n" % (a.size, a.size) + px.astype(">u2").tobytes())
        out = coded / f"{i:03d}.htj2k"
        subprocess.run([a.ojph, "-i", pgm, "-o", out.with_suffix(".j2c"), *HTJ2K_ARGS], check=True, capture_output=True)
        out.with_suffix(".j2c").rename(out)
        pgm.unlink()
        digests.append(frame_digest(px, True))
        sizes.append(out.stat().st_size)
    meta = {"frameCount": a.frames, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
            "window": {"center": [2048], "width": [4096], "function": "LINEAR"},
            "digests": {"algorithm": "xxh3-64", "frames": digests},
            "sourceFingerprint": xxhash.xxh3_64_hexdigest("".join(digests).encode())}
    (coded / "metadata.json").write_text(json.dumps(meta))
    subprocess.run([a.pack, "--metadata", coded / "metadata.json", "--frames", coded, "--output", a.out / "series.sbnd"],
                   check=True, capture_output=True)
    (a.out / "sizes.json").write_text(json.dumps(sizes))
    print(f"{a.frames} frames, {sum(sizes)} B, mean {sum(sizes) // a.frames} B, {a.out / 'series.sbnd'}")


if __name__ == "__main__":
    main()
