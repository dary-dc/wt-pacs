#!/usr/bin/env python3
"""The grey forms of docs/video-containers/evidence/element-colour-match.md §5: each range and bit depth with the sequence
header's colour description and the MP4 `colr` box, both, either and neither; and each coded form's own error.

usage: range.py DATA OUT     DATA holds fetch_data.sh's uscine_crc1/NNN.raw; writes OUT/uscine_crc1/<form>.mp4, .av1c, .obu
"""
import json
import os
import struct
import subprocess
import sys

import numpy as np

SET, W, H, RATE, GROUP = "uscine_crc1", 552, 421, 32, 8
CODES = {  # bits, range: the code of stored level s is lo + s * span / 255, rounded half up
    (8, "full"): (0, 255), (8, "limited"): (16, 219), (10, "limited"): (64, 876), (10, "full"): (0, 1023)}
CODED = [(8, "full", True), (8, "full", False), (8, "limited", True), (8, "limited", False),
         (10, "limited", True), (10, "limited", False), (10, "full", True)]
CONTAINERS = ["/moov", "/moov/trak", "/moov/trak/mdia", "/moov/trak/mdia/minf", "/moov/trak/mdia/minf/stbl",
              "/moov/trak/mdia/minf/stbl/stsd", "/moov/trak/mdia/minf/stbl/stsd/av01"]


def codes(stored, bits, rng):
    lo, span = CODES[(bits, rng)]
    return np.floor(lo + stored.astype(np.float64) * span / 255 + 0.5).astype(np.uint16)


def level(code, bits, rng):
    """The 8-bit level a right conversion shows for a code: what the engine should paint."""
    lo, span = CODES[(bits, rng)]
    return np.floor((code.astype(np.float64) - lo) * 255 / span + 0.5).clip(0, 255)


def y4m(frames, bits, rng):
    dtype, mid = (np.uint8, 128) if bits == 8 else (np.dtype("<u2"), 512)
    tag = "C420jpeg" if bits == 8 else "C420p10"
    out = [f"YUV4MPEG2 W{W} H{H} F{RATE}:1 Ip A1:1 {tag} XCOLORRANGE={rng.upper() if rng == 'full' else 'LIMITED'}\n".encode()]
    neutral = np.full(((H + 1) // 2, (W + 1) // 2), mid, dtype).tobytes()
    for f in frames:
        out += [b"FRAME\n", codes(f, bits, rng).astype(dtype).tobytes(), neutral, neutral]
    return b"".join(out)


def boxes(b, off=0, end=None, path=""):
    """Every box under the sample entry as (path, offset, size)."""
    end = len(b) if end is None else end
    while off < end:
        size, kind = struct.unpack(">I4s", b[off:off + 8])
        p = f"{path}/{kind.decode()}"
        yield p, off, size
        header = {"stsd": 16, "av01": 8 + 78}.get(kind.decode(), 8)
        if p in CONTAINERS:
            yield from boxes(b, off + header, off + size, p)
        off += size


def with_colr(b, full):
    """The same file with its colr box replaced: an nclx BT.709 box with the full-range bit `full`, or none for None."""
    found = {p: (o, s) for p, o, s in boxes(b)}
    colr = found.get(CONTAINERS[-1] + "/colr")
    entry = found[CONTAINERS[-1]]
    at, delta = (colr[0], -colr[1]) if colr else (entry[0] + entry[1], 0)
    if colr:
        b = b[:colr[0]] + b[colr[0] + colr[1]:]
    if full is not None:
        new = struct.pack(">I4s4sHHHB", 19, b"colr", b"nclx", 1, 1, 1, 0x80 if full else 0)
        b, delta = b[:at] + new + b[at:], delta + len(new)
    for p in CONTAINERS:
        o, s = found[p]
        b = b[:o] + struct.pack(">I", s + delta) + b[o + 4:]
    return b


def encode(frames, bits, rng, described, base, crf=8):
    signal = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"] if described else []
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "yuv4mpegpipe", "-i", "-", "-c:v", "libaom-av1",
                    "-cpu-used", "6", "-crf", str(crf), "-b:v", "0", "-lag-in-frames", "0", "-auto-alt-ref", "0",
                    "-aq-mode", "0", "-denoise-noise-level", "0", "-threads", "4", "-g", str(GROUP),
                    "-keyint_min", str(GROUP), "-pix_fmt", "yuv420p" if bits == 8 else "yuv420p10le",
                    "-color_range", "pc" if rng == "full" else "tv", *signal, "-video_track_timescale", "16384",
                    base + ".flat.mp4"], input=y4m(frames, bits, rng), check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", base + ".flat.mp4", "-c", "copy", "-movflags",
                    "+empty_moov+default_base_moof+frag_keyframe", "-frag_duration", "1", base + ".mp4"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", base + ".flat.mp4", "-c", "copy", "-f", "obu",
                    base + ".obu"], check=True)
    decoded = subprocess.run(["ffmpeg", "-loglevel", "error", "-c:v", "libdav1d", "-i", base + ".flat.mp4", "-f",
                              "rawvideo", "-"], capture_output=True, check=True).stdout  # the decoder's own planes: no range conversion
    os.remove(base + ".flat.mp4")
    planes = np.frombuffer(decoded, np.uint8 if bits == 8 else np.dtype("<u2"))
    return planes.reshape(len(frames), -1)[:, :W * H].reshape(len(frames), H, W)


def coding_error(frames, decoded, bits, rng):
    """The coded form against the stored levels, each code converted right: the view's own error at Q 8."""
    d = level(decoded, bits, rng) - np.stack(frames).astype(np.float64)
    mse = float((d ** 2).mean())
    return {"max": int(abs(d).max()), "mean": round(float(abs(d).mean()), 4), "psnr": round(10 * np.log10(255 ** 2 / mse), 2)}


if __name__ == "__main__":
    data, out = sys.argv[1:3]
    raws = sorted(f for f in os.listdir(os.path.join(data, SET)) if f.endswith(".raw"))
    frames = [np.fromfile(os.path.join(data, SET, f), np.uint8).reshape(H, W) for f in raws]
    dest = os.path.join(out, SET)
    os.makedirs(dest, exist_ok=True)
    np.stack(frames).tofile(os.path.join(dest, "stored.grey"))
    forms = {}
    for bits, rng, described in CODED:
        name = f"y{bits}-{rng}-{'desc' if described else 'nodesc'}"
        base = os.path.join(dest, name)
        decoded = encode(frames, bits, rng, described, base)
        error = coding_error(frames, decoded, bits, rng)
        b = open(base + ".mp4", "rb").read()
        found = {p: (o, s) for p, o, s in boxes(b)}
        av1c = found[CONTAINERS[-1] + "/av1C"]
        open(base + ".av1c", "wb").write(b[av1c[0] + 8:av1c[0] + av1c[1]])
        for colr in (True, False, None):
            if rng == "limited" and colr is True or rng == "full" and colr is False:
                continue
            form = f"{name}-{'colr' + ('full' if colr else 'limited') if colr is not None else 'nocolr'}"
            mp4 = with_colr(b, colr)
            open(os.path.join(dest, form + ".mp4"), "wb").write(mp4)
            forms[form] = {"bits": bits, "range": rng, "described": described, "colr": colr, "coded": name,
                           "mp4_bytes": len(mp4), "obu_bytes": os.path.getsize(base + ".obu"), "coding_error": error}
            print(form, forms[form])
        os.remove(base + ".mp4")
    json.dump({"set": SET, "width": W, "height": H, "frames": len(frames), "forms": forms},
              open(os.path.join(dest, "set.json"), "w"), indent=1)
