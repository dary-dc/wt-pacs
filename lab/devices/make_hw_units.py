#!/usr/bin/env python3
"""The hardware-decode probe's units: one lossless AV1 temporal unit per stream form and size, its planes' XXH3-64.

  usage: make_hw_units.py BUILD                  writes lab/devices/hw-units.json; BUILD is ingest/tools.sh's build
         make_hw_units.py BUILD SET_DIR OUT      writes OUT/SET-forms.sbnd: cell M5, the forms at the set's frame size

Each unit is coded by libaom as the ingest codes it (ingest/coded-frames/ingest.py) and decoded back by native
dav1d before it is written. The samples follow `pattern` and `ramp`, which hwdecode.js computes the same way, or
the set's middle frame, whose luma the bundle carries (lab/devices/README.md §The hardware-decode probe).
"""
import base64
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import xxhash

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ingest/coded-frames"))
sys.path.insert(0, str(ROOT / "lab/av1"))
import ingest  # noqa: E402
import size  # noqa: E402

# name: depth, ingest's stream layout, sizes, samples
FORMS = {
    "g8": (8, "400", (16, 256), "pattern"),
    "g10": (10, "400", (16, 256), "pattern"),
    "g8f": (8, "420", (16, 256), "pattern"),
    "g10f": (10, "420", (16, 256), "pattern"),
    "ramp10": (10, "420", (256,), "ramp"),
}
# Cell M5 (docs/phone-rows/next-round.md §Decode-option cells): name: depth, layout, at a volume's frame size.
VOLUME_FORMS = {"g10f": (10, "420"), "g8f": (8, "420"), "g10": (10, "400")}


def pattern(w, h, depth):
    """A diagonal gradient over the whole range with a fine texture on it."""
    y, x = np.mgrid[0:h, 0:w]
    top = (1 << depth) - 1
    return np.minimum((x + 3 * y) * (top + 1) // (4 * w) + ((x * y) & 7), top)


def ramp(w, h, depth):
    """Every 10-bit level once, in raster order, each over w·h/1024 samples."""
    y, x = np.mgrid[0:h, 0:w]
    return (y * w + x) * 1024 // (w * h)


def digest(plane, depth):
    return xxhash.xxh3_64_hexdigest(np.ascontiguousarray(plane, "u1" if depth == 8 else "<u2").tobytes())


def unit(build, work, name, depth, layout, px):
    """px (h×w) coded as one lossless unit; refused unless dav1d gives px back at its depth."""
    h, w = px.shape
    y4m, ivf = work / f"{name}.y4m", work / f"{name}.ivf"
    ingest.write_y4m(y4m, [px[..., None]], depth, layout)
    subprocess.run([build / f"aom-{ingest.AOM}/bin/aomenc", "-q", "-o", ivf, "--limit=1",
                    *ingest.encoder_args("cpu0", "plain", depth, layout), y4m], check=True, capture_output=True)
    data = ingest.ivf_units(ivf)[0]
    got, shape = ingest.decoded(build, "av1", data, px.size)
    if shape.bits != depth or not np.array_equal(got[..., 0], px):
        sys.exit(f"{name}: dav1d does not return its samples")
    neutral = np.full(((h + 1) // 2, (w + 1) // 2), 1 << (depth - 1))
    chroma = digest(neutral, depth) if layout == "420" else None
    return data, dict(name=name, width=w, height=h, depth=depth, layout=layout,
                      planes=dict(Y=digest(px, depth), U=chroma, V=chroma))


def synthetic(build, work, name, depth, layout, size, samples):
    px = {"pattern": pattern, "ramp": ramp}[samples](size, size, depth)
    data, u = unit(build, work, f"{name}-{size}", depth, layout, px)
    return dict(u, form=name, samples=samples, unit=base64.b64encode(data).decode())


def sbnd(path, meta, frames):
    """docs/FIXTURES.md §SBND: header, each frame's offset and length, the metadata, the frames."""
    m = json.dumps(meta, indent=1).encode()
    at, table = 16 + 12 * len(frames) + len(m), b""
    for f in frames:
        table += struct.pack("<QI", at, len(f))
        at += len(f)
    path.write_bytes(b"SBND" + struct.pack("<III", 1, len(m), len(frames)) + table + m + b"".join(frames))


def volume(build, work, set_dir, out):
    """Each VOLUME_FORMS unit of the set's middle frame, cut to its depth; a bundle frame each, then each depth's luma."""
    s = size.Set(set_dir)
    if s.signed or s.ch != 1:
        sys.exit(f"{s.name}: unsigned grey sets only")
    middle = s.n // 2
    frame = s.frame(middle)[..., 0].astype(np.int64)
    frames, lumas, units = [], {}, []
    for form, (depth, layout) in VOLUME_FORMS.items():
        px = frame >> max(0, s.stored - depth)
        data, u = unit(build, work, f"{s.name}-{form}", depth, layout, px)
        if depth not in lumas:
            lumas[depth] = px.astype("u1" if depth == 8 else "<u2").tobytes()
        units.append(dict(u, form=form, samples="frame", unitFrame=len(frames)))
        frames.append(data)
    for u in units:
        u["lumaFrame"] = len(frames) + list(lumas).index(u["depth"])
    meta = dict(aom=ingest.AOM, decoders=ingest.DECODERS, source=dict(set=s.name, frame=middle), units=units)
    sbnd(out / f"{s.name}-forms.sbnd", meta, frames + list(lumas.values()))


def main():
    build = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        if len(sys.argv) == 4:
            return volume(build, Path(tmp), Path(sys.argv[2]), Path(sys.argv[3]))
        units = [synthetic(build, Path(tmp), n, d, lay, s, smp) for n, (d, lay, sizes, smp) in FORMS.items() for s in sizes]
    out = dict(aom=ingest.AOM, decoders=ingest.DECODERS, units=units)
    (ROOT / "lab/devices/hw-units.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
