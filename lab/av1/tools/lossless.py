"""Lossless AV1 payloads (docs/av1/payload-format.md), plain or optimized: the lab's route, not the product's.
Every frame is checked alone, in-process, against the samples its checksum was written from, as the product's
ingest checks its own (ingest/coded-frames/ingest.py, whose pinned tools, decoders and payload this shares).
"""
import functools
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "ingest/coded-frames"))
import ingest  # noqa: E402
from ingest import AOM, FLAG_SIGNED, MAX_BITS, Refused, container  # noqa: E402

FLAG_RCT = 2
MAX_SPLIT = 8


def optimized_split(bits):
    """k by depth after the offset: docs/av1/payload-format.md §Representation at ingest."""
    return 0 if bits <= 9 else 3 if bits == 13 else 2


def plan(s, representation, split=None):
    """The header and the streams: [(depth, layout, frame → int array h×w×c in coded planes)], layout "444" or
    "400". `split` forces grey's k; None takes the representation's."""
    v = functools.lru_cache(1)(lambda i: s.frame(i).astype(np.int32) + s.offset)
    bits = max(1, int(s.hi + s.offset).bit_length())
    if s.ch == 3:
        if bits > 8:
            raise Refused(f"RGB of {bits} bits: no modality needs it and aomenc 3.15.1 cannot")
        if representation == "plain":
            return dict(bits=8, depth=8, split=0, flags=0), [(8, "444", lambda i: v(i)[..., [1, 2, 0]])]

        def rct(i):
            r, g, b = (v(i)[..., c] for c in range(3))
            return np.stack([(r + 2 * g + b) >> 2, b - g + 256, r - g + 256], -1)
        return dict(bits=8, depth=10, split=0, flags=FLAG_RCT), [(10, "444", rct)]
    if bits > MAX_BITS:
        raise Refused(f"grey of {bits} bits after the offset, over {MAX_BITS}")
    if split is None and bits > 14:
        raise Refused(f"grey of {bits} bits after the offset: no default layout over 14 bits, serve HTJ2K or --split")
    if split is None:
        split = max(0, bits - 12) if representation == "plain" else optimized_split(bits)
    if not 0 <= split <= MAX_SPLIT:
        raise Refused(f"split {split}, not 0 to {MAX_SPLIT}: the low stream is 8-bit")
    depth = container(bits - split)
    streams = [(depth, "400", lambda i: v(i) >> split)]
    if split:
        streams.append((8, "400", lambda i: v(i) & ((1 << split) - 1)))
    flags = FLAG_SIGNED if s.signed else 0
    return dict(bits=bits, depth=depth, split=split, flags=flags), streams


def encoder_args(preset, representation, depth, layout):
    kind, _, n = preset.partition(":")
    speed = ["--cpu-used=0"] if kind == "cpu0" else (["--allintra"] if kind == "allintra" else []) + [f"--cpu-used={n}"]
    profile = 2 if depth == 12 else (1 if layout == "444" else 0)
    args = ["--ivf", "--lossless=1", f"--bit-depth={depth}", f"--input-bit-depth={depth}", "--kf-max-dist=0",
            "--threads=1", f"--profile={profile}", *speed]
    if representation == "optimized":
        args += ["--tune-content=screen", "--sb-size=64"]
    # Identity under BT.709 primaries and the sRGB transfer is AV1's RGB signal: WebCodecs reports no matrix.
    rgb = ["--color-primaries=bt709", "--transfer-characteristics=srgb", "--matrix-coefficients=identity"]
    return args + {"400": ["--monochrome"], "420": [], "444": rgb}[layout]


def write_y4m(path, frames, depth, layout):
    """Three channels as 4:4:4, the first as luma; "420" is grey at full range with mid-grey chroma (SVT-AV1's input);
    "400" is the product's grey."""
    if layout == "400":
        return ingest.write_y4m(path, frames, depth)
    h, w = frames[0].shape[:2]
    tag = ("444" if layout == "444" else "420") + ("" if depth == 8 else f"p{depth}")
    # Firefox expands limited-range grey on its way to RGB; at full range Y comes back as R = G = B. lab/av1/exact/engine-readback
    full = " XCOLORRANGE=FULL" if layout == "420" else ""
    dt = "u1" if depth == 8 else "<u2"
    neutral = np.full(((h + 1) // 2, (w + 1) // 2), 1 << (depth - 1), dt)
    with open(path, "wb") as fh:
        fh.write(f"YUV4MPEG2 W{w} H{h} F25:1 Ip A1:1 C{tag}{full}\n".encode())
        for px in frames:
            px = px.astype(dt)
            planes = [px[..., c] for c in range(3)] if layout == "444" else [px[..., 0], neutral, neutral]
            fh.write(b"FRAME\n" + b"".join(np.ascontiguousarray(q).tobytes() for q in planes))


def merge(header, pictures):
    top = pictures[0]
    if header["flags"] & FLAG_RCT:
        y, cb, cr = top[..., 0], top[..., 1] - 256, top[..., 2] - 256
        g = y - ((cb + cr) >> 2)
        return np.stack([cr + g, g, cb + g], -1)
    if top.shape[2] == 3:
        return top[..., [2, 0, 1]]
    return (top << header["split"]) | pictures[1] if header["split"] else top


def encode(build, work, px, depth, layout, preset, representation):
    """One frame's stream as one unit, in an encoder run of its own: libaom carries state across keyframes,
    so a run of several would make a frame's bytes depend on --jobs (lab/av1/exact/coded-frame/README.md §One pipeline)."""
    y4m, ivf = work / "in.y4m", work / "out.ivf"
    write_y4m(y4m, [px], depth, layout)
    subprocess.run([build / f"aom-{AOM}/bin/aomenc", "-q", "-o", ivf, "--limit=1",
                    *encoder_args(preset, representation, depth, layout), y4m], check=True, capture_output=True)
    (unit,) = ingest.ivf_units(ivf)
    return unit


def av1(build, s, work, a, b, representation, split, preset):
    """Frames [a, b) as payloads, every frame checked alone."""
    header, streams = plan(s, representation, split)
    header["offset"] = s.offset
    out = []
    for i in range(a, b):
        units = [encode(build, work, plane(i), depth, layout, preset, representation) for depth, layout, plane in streams]
        pictures = []
        for j, unit in enumerate(units):
            px, shape = ingest.decoded(build, "av1", unit, s.h * s.w * s.ch)
            if shape.bits != streams[j][0]:
                raise Refused(f"frame {i}: stream {j} decoded at {shape.bits} bits, coded at {streams[j][0]}")
            pictures.append(px)
        if not ingest.matches(s, ingest.raw_digest(s.frame(i)), merge(header, pictures)[:s.h, :s.w]):
            raise Refused(f"frame {i} does not decode back to its source")
        frame = struct.pack("<I", len(units[0])) + units[0] + units[1] if len(units) == 2 else units[0]
        out.append((i, ingest.payload(header, [frame])))
    return out


def chunk(job):
    build, s, *rest = job
    ingest.pinned(build, "av1")
    with tempfile.TemporaryDirectory() as tmp:
        return av1(build, s, Path(tmp), *rest)


def coded(build, s, n, jobs, representation="optimized", split=None, preset="cpu0"):
    """Frames [0, n) of a series as lossless payloads, every one checked, in frame order; Refused if any is not exact."""
    per = -(-n // jobs)
    piece = s.part if hasattr(s, "part") else lambda a, b: s
    work = [(build.resolve(), piece(i, min(i + per, n)), i, min(i + per, n), representation, split, preset)
            for i in range(0, n, per)]
    ingest.pinned(build.resolve(), "av1")
    plan(s, representation, split)
    with ProcessPoolExecutor(jobs) as pool:
        return [x for part in pool.map(chunk, work) for x in part]


def wide(bits, signed, offset):
    """Whether decodeFrame hands on two bytes a sample of an AV1 payload: client/decode/av1-frame.js's rule."""
    return bits > 8 or bool(signed) and not (offset <= 128 and (1 << bits) - 1 - offset <= 127)


def digests(s, n, representation="optimized", split=None):
    """`metadata.json`'s `digests` for a lossless AV1 series: two bytes a sample over the payload's 8 bits."""
    two = wide(plan(s, representation, split)[0]["bits"], s.signed, s.offset)
    return dict(algorithm="xxh3-64", frames=[ingest.frame_digest(s.frame(i), two) for i in range(n)])
