#!/usr/bin/env python3
"""Three frames a set, by hand: the bundle's codestream decoded, against the samples cut from the file's own bytes.

usage: hand.py FP_ROOT BUILD DATA WORK SET SRC
The pixel data is found by its tag in the raw file (explicit VR LE, OW/OB), not by check.py's reader nor dicom_series.
InstanceNumber, rescale and window are read with pydicom only to choose which file is which frame and what metadata
the frame must carry.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
import pydicom

fp, build, data, work = map(Path, sys.argv[1:5])
name, src = sys.argv[5], data / sys.argv[6]
sys.path.insert(0, str(fp / "ingest/coded-frames"))
import ingest  # noqa: E402

bundle = work / name / f"{name}.sbnd"
meta = json.loads(bundle.with_suffix(".metadata.json").read_text())
b = bundle.read_bytes()
assert b[:4] == b"SBND"
version, mlen, n = struct.unpack_from("<III", b, 4)
table = [struct.unpack_from("<QI", b, 16 + 12 * i) for i in range(n)]


def bundle_frame(i):
    off, ln = table[i]
    px, _ = ingest.decoded(build, "htj2k", b[off:off + ln], 1 << 22)
    return px[:, :, 0]


def pixel_bytes(path):
    raw = path.read_bytes()
    k = raw.rfind(b"\xe0\x7f\x10\x00")
    vr = raw[k + 4:k + 6]
    assert vr in (b"OW", b"OB"), vr
    ln = struct.unpack_from("<I", raw, k + 8)[0]
    return raw[k + 12:k + 12 + ln]


def stored(v, d):
    hb, bs, signed = int(d.HighBit), int(d.BitsStored), int(d.PixelRepresentation)
    v = (v.astype(np.int64) >> (hb + 1 - bs)) & ((1 << bs) - 1)
    return np.where(v >> (bs - 1) == 1, v - (1 << bs), v) if signed else v


def per_frame(i):
    p = meta.get("perFrame", {})
    return {k: (p[k][i] if k in p else meta.get(k)) for k in ("rescale", "window")}


if src.is_file():
    d = pydicom.dcmread(src, stop_before_pixels=True)
    files = [(src, j) for j in range(int(d.NumberOfFrames))]
    heads = {src: d}
else:
    heads = {f: pydicom.dcmread(f, stop_before_pixels=True) for f in src.iterdir()}
    ordered = sorted(heads, key=lambda f: int(heads[f].InstanceNumber))
    files = [(f, 0) for f in ordered]
assert len(files) == n, (len(files), n)
picks = sorted({0, n // 2, n - 1})
for i in picks:
    f, j = files[i]
    d = heads[f]
    r, c = int(d.Rows), int(d.Columns)
    v = np.frombuffer(pixel_bytes(f), "<u2")[j * r * c:(j + 1) * r * c].reshape(r, c)
    mine, theirs = stored(v, d), bundle_frame(i)
    g = d.PerFrameFunctionalGroupsSequence[j] if "PerFrameFunctionalGroupsSequence" in d else d
    sh = d.SharedFunctionalGroupsSequence[0] if "SharedFunctionalGroupsSequence" in d else d

    def find(seq, kw):
        for grp in (g, sh, d):
            if seq in grp and kw in grp[seq][0]:
                return grp[seq][0][kw].value
        return d.get(kw)

    slope = find("PixelValueTransformationSequence", "RescaleSlope")
    centre = find("FrameVOILUTSequence", "WindowCenter")
    pf = per_frame(i)
    print(json.dumps({"set": name, "frame": i, "file": f.name if f != src else f"frame {j}",
                      "samplesEqual": bool(np.array_equal(mine, theirs)), "min": int(mine.min()), "max": int(mine.max()),
                      "fileSlope": float(slope) if slope is not None else None, "bundleRescale": pf["rescale"],
                      "fileCentre": [float(x) for x in (centre if isinstance(centre, pydicom.multival.MultiValue) else [centre])] if centre is not None else None,
                      "bundleWindow": pf["window"]}))
