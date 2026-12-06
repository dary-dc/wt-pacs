#!/usr/bin/env python3
"""The DBT hardware view's units: dbts_b1's view as 10-bit 4:2:0 with neutral chroma, whole and as a 1920 x 1080 crop.

  usage: make_dbt_units.py BUILD SETDIR [--slices N]    BUILD from ingest/tools.sh; SETDIR lab/av1/data/dbts_b1

Writes lab/devices/hw-dbt-units.json (the index) and hw-dbt-units.bin (the coded frames, then a depth slice's exact
samples and its view's luma as little-endian uint16). Each slice is a key frame at the view's settings (Q 8, G 1),
decoded back by native dav1d, whose luma XXH3-64 the page checks the software arm against. docs/decode/hardware.md §23
"""
import json
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import xxhash

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ingest/coded-frames"))
sys.path.insert(0, str(ROOT / "lab/av1"))
import ingest  # noqa: E402
from size import Set  # noqa: E402

GREY420 = ["--color-primaries=bt709", "--transfer-characteristics=bt709", "--matrix-coefficients=bt709"]
# (name, width, height): the view's own size (level 5.0), and the 1080p every Android AV1 hardware decoder must take.
SIZES = [("full", 2560, 3328), ("crop", 1920, 1080)]


def cut(frame, w, h):
    top, left = (frame.shape[0] - h) // 2, (frame.shape[1] - w) // 2
    return np.ascontiguousarray(frame[top:top + h, left:left + w])


def slice_unit(job):
    """One slice coded alone and decoded back: its unit, and its view's luma."""
    build, setdir, i, w, h = job
    s = Set(Path(setdir))
    exact = cut(s.frame(i)[..., 0].astype(np.int32) + s.offset, w, h)
    with tempfile.TemporaryDirectory() as tmp:
        y4m, ivf, yuv = Path(tmp, "in.y4m"), Path(tmp, "out.ivf"), Path(tmp, "out.yuv")
        ingest.write_y4m(y4m, [exact[..., None]], 10, "420")
        args = [a for a in ingest.lossy_args(8, 1, 10) if a != "--monochrome"] + GREY420
        subprocess.run([build / f"aom-{ingest.AOM}/bin/aomenc", "-q", "-o", ivf, "--limit=1", *args, y4m], check=True, capture_output=True)
        data = ingest.ivf_units(ivf)[0]
        subprocess.run([build / "dav1d/bin/dav1d", "-q", "-i", ivf, "-o", yuv, "--muxer", "yuv"], check=True, capture_output=True,
                       env={"LD_LIBRARY_PATH": str(build / "dav1d/lib")})
        out = np.fromfile(yuv, "<u2")
    luma, chroma = out[:w * h], out[w * h:]
    if out.size != w * h + 2 * ((w + 1) // 2) * ((h + 1) // 2) or np.any(chroma != 512):
        sys.exit(f"{w}x{h} slice {i}: dav1d does not return neutral 4:2:0")
    return data, luma.astype("<u2"), exact.astype("<u2")


def main():
    build, setdir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    n = Set(setdir).n
    if "--slices" in sys.argv:
        n = min(n, int(sys.argv[sys.argv.index("--slices") + 1]))
    depth = n // 2
    blob, sizes = bytearray(), []
    with Pool() as pool:
        for name, w, h in SIZES:
            got = pool.map(slice_unit, [(build, setdir, i, w, h) for i in range(n)])
            slices = []
            for data, luma, _ in got:
                slices.append(dict(offset=len(blob), bytes=len(data), luma=xxhash.xxh3_64_hexdigest(luma.tobytes())))
                blob += data
            exact_at = len(blob)
            blob += got[depth][2].tobytes()
            view_at = len(blob)
            blob += got[depth][1].tobytes()
            sizes.append(dict(name=name, width=w, height=h, slices=slices, depth=dict(slice=depth, exact=exact_at, view=view_at)))
            total = sum(x["bytes"] for x in slices)
            print(f"{name} {w}x{h}: {n} slices, {total} B, {total / (n * w * h):.4f} B a pixel")
    (ROOT / "lab/devices/hw-dbt-units.bin").write_bytes(blob)
    index = dict(set=setdir.name, aom=ingest.AOM, q=8, g=1, sizes=sizes)
    (ROOT / "lab/devices/hw-dbt-units.json").write_text(json.dumps(index) + "\n")


if __name__ == "__main__":
    main()
