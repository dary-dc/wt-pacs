#!/usr/bin/env python3
"""The forms of docs/video-containers/evidence/element-colour-match.md §1, as fragmented MP4, and each set's stored frames.

usage: colour.py DATA OUT SET...   DATA holds fetch_data.sh's OUT/<set>/NNN.raw; writes OUT/<set>/<form>.mp4 and OUT/<set>/stored.rgb
"""
import json
import os
import subprocess
import sys

import numpy as np

RATE, GROUP = 32, 8
SIZES = {"uscine_crc1": (552, 421, 1), "usrgb_crc": (1024, 768, 3), "usrgb_apollo": (960, 720, 3), "usb_cine_rgb": (None, None, 3)}
KR_KB = {"709": (0.2126, 0.0722), "601": (0.299, 0.114)}
SIGNAL = {"709": ["-colorspace", "bt709"], "601": ["-colorspace", "smpte170m"]}
GREY = {  # form: (range, matrix signalled, coding, chroma)
    "g-full": ("full", "709", "q8", "420"),
    "g-full-unsig": ("full", None, "q8", "420"),
    "g-limited": ("limited", "709", "q8", "420"),
    "g-400": ("full", None, "q8", "400"),
    "g-full-lossless": ("full", "709", "lossless", "420"),
}
COLOUR = {  # form: (range, matrix, signalled, coding, chroma)
    "c709-full": ("full", "709", True, "q8", "420"),
    "c709-full-unsig": ("full", "709", False, "q8", "420"),
    "c601-full": ("full", "601", True, "q8", "420"),
    "c601-full-unsig": ("full", "601", False, "q8", "420"),
    "c709-limited": ("limited", "709", True, "q8", "420"),
    "c709-full-lossless": ("full", "709", True, "lossless", "420"),
    "c709-full-444": ("full", "709", True, "lossless", "444"),
}


def half_up(x):
    return np.floor(x + 0.5).clip(0, 255).astype(np.uint8)


def ycbcr(rgb, matrix, rng):
    kr, kb = KR_KB[matrix]
    r, g, b = (rgb[..., i].astype(np.float64) for i in range(3))
    y = kr * r + (1 - kr - kb) * g + kb * b
    cb, cr = (b - y) / (2 * (1 - kb)), (r - y) / (2 * (1 - kr))
    if rng == "limited":
        return y * 219 / 255 + 16, cb * 224 / 255 + 128, cr * 224 / 255 + 128
    return y, cb + 128, cr + 128


def subsample(c):
    h, w = c.shape
    c = np.pad(c, ((0, h % 2), (0, w % 2)), mode="edge")
    return c.reshape(c.shape[0] // 2, 2, c.shape[1] // 2, 2).mean(axis=(1, 3))


def planes(frame, form, spec):
    """Y, Cb, Cr as uint8 for one frame, or Y alone for 4:0:0."""
    if len(spec) == 4:  # grey
        rng, _, _, chroma = spec
        y = frame.astype(np.float64)
        y = y * 219 / 255 + 16 if rng == "limited" else y
        if chroma == "400":
            return [half_up(y)]
        h, w = frame.shape
        neutral = np.full(((h + 1) // 2, (w + 1) // 2), 128, np.uint8)
        return [half_up(y), neutral, neutral]
    rng, matrix, _, _, chroma = spec
    y, cb, cr = ycbcr(frame, matrix, rng)
    if chroma == "444":
        return [half_up(y), half_up(cb), half_up(cr)]
    return [half_up(y), half_up(subsample(cb)), half_up(subsample(cr))]


def y4m(frames, form, spec, w, h):
    chroma = spec[-1]
    tag = {"420": "C420jpeg", "444": "C444", "400": "Cmono"}[chroma]
    rng = "FULL" if spec[0] == "full" else "LIMITED"
    out = [f"YUV4MPEG2 W{w} H{h} F{RATE}:1 Ip A1:1 {tag} XCOLORRANGE={rng}\n".encode()]
    for f in frames:
        out.append(b"FRAME\n")
        out += [p.tobytes() for p in planes(f, form, spec)]
    return b"".join(out)


def encode(frames, form, spec, w, h, path):
    grey = len(spec) == 4
    matrix = spec[1] if grey else (spec[1] if spec[2] else None)
    signal = ["-color_primaries", "bt709", "-color_trc", "bt709", *SIGNAL[matrix]] if matrix else []
    coding = ["-crf", "0" if spec[-2] == "lossless" else "8", "-b:v", "0"]  # crf 0 is libaom's lossless; ffmpeg 6.1 has no -lossless
    pix = {"420": "yuv420p", "444": "yuv444p", "400": "gray"}[spec[-1]]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "yuv4mpegpipe", "-i", "-", "-c:v", "libaom-av1",
                    "-cpu-used", "6", *coding, "-lag-in-frames", "0", "-auto-alt-ref", "0", "-aq-mode", "0",
                    "-denoise-noise-level", "0", "-threads", "4", "-g", str(GROUP), "-keyint_min", str(GROUP),
                    "-pix_fmt", pix, "-color_range", "pc" if spec[0] == "full" else "tv", *signal,
                    "-video_track_timescale", "16384", path + ".flat.mp4"], input=y4m(frames, form, spec, w, h), check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path + ".flat.mp4", "-c", "copy", "-movflags",
                    "+empty_moov+default_base_moof+frag_keyframe", "-frag_duration", "1", path], check=True)
    os.remove(path + ".flat.mp4")


def load(data, name):
    w, h, c = SIZES[name]
    files = sorted(f for f in os.listdir(os.path.join(data, name)) if f.endswith(".raw"))
    raw = [np.fromfile(os.path.join(data, name, f), np.uint8) for f in files]
    if w is None:  # the lossy-sourced clip: its size from its byte count, 4:3 or wider is not assumed
        h_w = json.load(open(os.path.join(data, name, "shape.json")))
        h, w = h_w
    shape = (h, w, c) if c == 3 else (h, w)
    return [r.reshape(shape) for r in raw], w, h


if __name__ == "__main__":
    data, out, *sets = sys.argv[1:]
    for name in sets:
        frames, w, h = load(data, name)
        dest = os.path.join(out, name)
        os.makedirs(dest, exist_ok=True)
        stored = np.stack([np.repeat(f[..., None], 3, axis=2) if f.ndim == 2 else f for f in frames])
        stored.tofile(os.path.join(dest, "stored.rgb"))
        forms = GREY if frames[0].ndim == 2 else COLOUR
        json.dump({"width": w, "height": h, "frames": len(frames), "grey": frames[0].ndim == 2, "forms": list(forms)},
                  open(os.path.join(dest, "set.json"), "w"))
        for form, spec in forms.items():
            encode(frames, form, spec, w, h, os.path.join(dest, form + ".mp4"))
            print(name, form, os.path.getsize(os.path.join(dest, form + ".mp4")), "bytes")
