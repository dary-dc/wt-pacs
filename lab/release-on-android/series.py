#!/usr/bin/env python3
"""A synthetic HTJ2K series whose frames all differ, each coded lossless and checked back, its metadata carrying each
frame's XXH3-64 as the ingest writes it (docs/FIXTURES.md §Frame digests). docs/client/evidence/release-on-an-android-emulator.md

  series.py --ojph DIR --out DIR [--frames 160] [--size 1024]
    DIR/bin/ojph_compress and ojph_expand; writes OUT/frames/NNN.htj2k and OUT/metadata.json
"""
import argparse
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import xxhash

BITS = 12
# ingest/coded-frames/ingest.py HTJ2K_ARGS
HTJ2K_ARGS = ["-num_decomps", "5", "-block_size", "{64,64}", "-prog_order", "RPCL", "-reversible", "true"]


def frame(i, n, size):
    """A ramp that turns with i, a bar at i's place and a seeded noise: no two frames alike."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float64) / size
    angle = 2 * np.pi * i / n
    ramp = (np.cos(angle) * x + np.sin(angle) * y + 1.5) / 3
    px = ramp * ((1 << BITS) - 1) * 0.8
    bar = int(size * i / n)
    px[:, bar:bar + max(2, size // n)] = (1 << BITS) - 1
    px += np.random.default_rng(i).integers(0, 16, (size, size))
    return np.clip(px, 0, (1 << BITS) - 1).astype(np.uint16)


def pgm(path, px):
    path.write_bytes(b"P5\n%d %d\n%d\n" % (px.shape[1], px.shape[0], (1 << BITS) - 1) + px.astype(">u2").tobytes())


def read_pgm(path):
    data = path.read_bytes()
    magic, w, h, _maxval, body = data.split(maxsplit=4)
    assert magic == b"P5"
    return np.frombuffer(body, ">u2").reshape(int(h), int(w))


def digest(px):
    return xxhash.xxh3_64_hexdigest(np.ascontiguousarray(px, "<u2").tobytes())


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--ojph", type=Path, required=True)
    a.add_argument("--out", type=Path, required=True)
    a.add_argument("--frames", type=int, default=160)
    a.add_argument("--size", type=int, default=1024)
    args = a.parse_args()
    frames = args.out / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "LD_LIBRARY_PATH": str(args.ojph / "lib")}
    src, back = args.out / "in.pgm", args.out / "back.pgm"
    digests = []
    for i in range(args.frames):
        px = frame(i, args.frames, args.size)
        pgm(src, px)
        cs = frames / f"{i:03d}.htj2k"
        subprocess.run([args.ojph / "bin/ojph_compress", "-i", src, "-o", cs, *HTJ2K_ARGS], check=True, capture_output=True, env=env)
        subprocess.run([args.ojph / "bin/ojph_expand", "-i", cs, "-o", back], check=True, capture_output=True, env=env)
        if digest(read_pgm(back)) != digest(px):
            raise SystemExit(f"frame {i} does not decode back to its source")
        digests.append(digest(px))
    if len(set(digests)) != len(digests):
        raise SystemExit("two frames share a digest")
    src.unlink()
    back.unlink()
    meta = {"frameCount": args.frames, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
            "window": {"center": [1 << (BITS - 1)], "width": [1 << BITS], "function": "LINEAR"},
            "digests": {"algorithm": "xxh3-64", "frames": digests}}
    (args.out / "metadata.json").write_text(json.dumps(meta))
    print(f"{args.frames} frames of {args.size}², {sum(f.stat().st_size for f in frames.iterdir())} bytes coded")


if __name__ == "__main__":
    main()
