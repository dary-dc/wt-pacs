#!/usr/bin/env python3
"""The warm codestreams of lab/exact-levers/README.md, coded as the exact series is (ingest.HTJ2K_ARGS):
`tile`, the middle SIDE x SIDE of frame 0, real samples at the series' depth; `flat`, the whole frame size, every sample 0.

usage: warm.py BUILD SETDIR OUTDIR [SIDE]   BUILD as ingest/tools.sh made it; SETDIR one set of lab/av1/data
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lab/av1"), str(ROOT / "ingest/coded-frames")]
from ingest import HTJ2K_ARGS  # noqa: E402
from size import Set  # noqa: E402


def code(build, px, maxval, out):
    with tempfile.TemporaryDirectory() as work:
        src = Path(work) / "in.pgm"
        h, w = px.shape
        src.write_bytes(b"P5\n%d %d\n%d\n" % (w, h, maxval) + px.astype(">u2" if maxval > 255 else "u1").tobytes())
        subprocess.run([build / "openjph/bin/ojph_compress", "-i", src, "-o", out, *HTJ2K_ARGS], check=True,
                       capture_output=True, env={"LD_LIBRARY_PATH": str(build / "openjph/lib")})
    print(out, out.stat().st_size, "B", f"{w}x{h}")


def main(build, setdir, outdir, side=512):
    s = Set(Path(setdir))
    if s.ch != 1 or s.signed:
        sys.exit("one unsigned channel only: the sets this cell times")
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    px = s.frame(0).reshape(s.h, s.w)
    y, x = (s.h - side) // 2, (s.w - side) // 2
    maxval = (1 << s.stored) - 1
    code(Path(build), px[y:y + side, x:x + side], maxval, out / f"{s.name}-tile.j2c")
    code(Path(build), np.zeros((s.h, s.w), np.uint16), maxval, out / f"{s.name}-flat.j2c")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:]))
