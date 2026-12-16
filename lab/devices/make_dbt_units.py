#!/usr/bin/env python3
"""The DBT hardware view's units: dbts_b1's view as 10-bit 4:2:0 with neutral chroma, whole and as a 1920 x 1080 crop,
at the view's two group lengths.

  usage: make_dbt_units.py BUILD SETDIR [--slices N]    BUILD from ingest/tools.sh; SETDIR lab/av1/data/dbts_b1

Writes lab/devices/hw-dbt-units.json (the index) and hw-dbt-units.bin (the coded frames, then a depth slice's exact
samples and its view's luma as little-endian uint16). At Q 8, G 1 each slice is a key frame coded alone; at G 8 the
volume is one stream, a key frame every 8 slices. Each stream is decoded back by native dav1d, whose luma XXH3-64 the
page checks the software arm against. docs/decode/hardware.md §23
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
GROUPS = [1, 8]
SEQUENCE_HEADER = 1


def cut(frame, w, h):
    top, left = (frame.shape[0] - h) // 2, (frame.shape[1] - w) // 2
    return np.ascontiguousarray(frame[top:top + h, left:left + w])


def obu_types(unit):
    """The OBU types of one temporal unit, each OBU with its size field (aomenc writes them so)."""
    types, pos = [], 0
    while pos < len(unit):
        head = unit[pos]
        pos += 2 if head & 4 else 1
        size = shift = 0
        while True:
            b = unit[pos]
            pos += 1
            size |= (b & 0x7F) << shift
            shift += 7
            if not b & 0x80:
                break
        types.append((head >> 3) & 0xF)
        pos += size
    return types


def stream_units(job):
    """Slices `first` to `first + count` coded as one stream of groups of `g` and decoded back: each unit, its view's luma, and the exact slices."""
    build, setdir, first, count, w, h, g = job
    s = Set(Path(setdir))
    exact = [cut(s.frame(i)[..., 0].astype(np.int32) + s.offset, w, h) for i in range(first, first + count)]
    with tempfile.TemporaryDirectory() as tmp:
        y4m, ivf, yuv = Path(tmp, "in.y4m"), Path(tmp, "out.ivf"), Path(tmp, "out.yuv")
        ingest.write_y4m(y4m, [e[..., None] for e in exact], 10, "420")
        args = [a for a in ingest.lossy_args(8, g, 10) if a != "--monochrome"] + GREY420
        subprocess.run([build / f"aom-{ingest.AOM}/bin/aomenc", "-q", "-o", ivf, f"--limit={count}", *args, y4m], check=True, capture_output=True)
        units = ingest.ivf_units(ivf)
        subprocess.run([build / "dav1d/bin/dav1d", "-q", "-i", ivf, "-o", yuv, "--muxer", "yuv"], check=True, capture_output=True,
                       env={"LD_LIBRARY_PATH": str(build / "dav1d/lib")})
        out = np.fromfile(yuv, "<u2")
    frame = w * h + 2 * ((w + 1) // 2) * ((h + 1) // 2)
    if len(units) != count or out.size != count * frame:
        sys.exit(f"{w}x{h} G {g} from slice {first}: {len(units)} units and {out.size / frame} frames for {count} slices")
    got = []
    for k in range(count):
        luma, chroma = out[k * frame:k * frame + w * h], out[k * frame + w * h:(k + 1) * frame]
        if np.any(chroma != 512):
            sys.exit(f"{w}x{h} G {g} slice {first + k}: dav1d does not return neutral 4:2:0")
        key = (first + k) % g == 0
        if (SEQUENCE_HEADER in obu_types(units[k])) != key:
            sys.exit(f"{w}x{h} G {g} slice {first + k}: a sequence header must open each group's key frame, and only it")
        got.append((units[k], key, luma.astype("<u2"), exact[k].astype("<u2")))
    return got


def main():
    build, setdir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    n = Set(setdir).n
    if "--slices" in sys.argv:
        n = min(n, int(sys.argv[sys.argv.index("--slices") + 1]))
    depth = n // 2
    blob, sizes = bytearray(), []
    with Pool() as pool:
        for g in GROUPS:
            for name, w, h in SIZES:
                # A group is coded as the product codes it, from its own key frame; groups are independent, so they run apart.
                jobs = [(build, setdir, i, min(g, n - i), w, h, g) for i in range(0, n, g)]
                got = [u for part in pool.map(stream_units, jobs) for u in part]
                slices = []
                for data, key, luma, _ in got:
                    slices.append(dict(offset=len(blob), bytes=len(data), key=key, luma=xxhash.xxh3_64_hexdigest(luma.tobytes())))
                    blob += data
                exact_at = len(blob)
                blob += got[depth][3].tobytes()
                view_at = len(blob)
                blob += got[depth][2].tobytes()
                sizes.append(dict(name=f"{name} G {g}", width=w, height=h, g=g, slices=slices, depth=dict(slice=depth, exact=exact_at, view=view_at)))
                total = sum(x["bytes"] for x in slices)
                print(f"{name} G {g} {w}x{h}: {n} slices, {total} B, {total / (n * w * h):.4f} B a pixel")
    (ROOT / "lab/devices/hw-dbt-units.bin").write_bytes(blob)
    index = dict(set=setdir.name, aom=ingest.AOM, q=8, sizes=sizes)
    (ROOT / "lab/devices/hw-dbt-units.json").write_text(json.dumps(index) + "\n")


if __name__ == "__main__":
    main()
