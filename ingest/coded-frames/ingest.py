"""A series as the served HTJ2K, nothing at all unless every frame decodes back, in-process, to the samples its
checksum was written from; or as optimal quality, lossy AV1 whose every frame decodes from its group's keyframe
(docs/av1/payload-format.md §Optimal quality). Lossless AV1 is the lab's: lab/av1/tools/lossless.py.

`coded()` is the entry: ingest/from-dicom codes through it; the lab's command is lab/av1/tools/ingest_coded.py.
"""
import ctypes
import functools
import hashlib
import struct
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import xxhash

ROOT = Path(__file__).resolve().parents[2]
AOM = "3.15.1"
DECODERS = "dav1d 1.5.4-0-g54706fc, openjph 0.31.0"
FLAG_SIGNED = 1
MAX_BITS = 16
MAX_Q = 63
CUT_DEPTH = 10
HTJ2K_ARGS = ["-num_decomps", "5", "-block_size", "{64,64}", "-prog_order", "RPCL", "-reversible", "true"]


def container(bits):
    for b in (8, 10, 12):
        if bits <= b:
            return b
    raise Refused(f"a top stream of {bits} bits, over 12")


class Refused(Exception):
    pass


def ivf_units(path):
    raw, pos, units = path.read_bytes(), 32, []
    while pos < len(raw):
        n = int.from_bytes(raw[pos:pos + 4], "little")
        units.append(raw[pos + 12:pos + 12 + n])
        pos += 12 + n
    return units


def exact(s, i, samples):
    """The lab's check: samples (h, w, ch) in coded values, back to stored order, against the fetch's SHA-256."""
    stored = (samples.astype(np.int32) - s.offset).astype(s.dtype)
    return hashlib.sha256(np.ascontiguousarray(stored).tobytes()).hexdigest() == s.truth[i]


def raw_digest(px):
    """The ingest's raw-frame check: XXH3-64 of a frame's samples as read (docs/ingest/README.md §2)."""
    return xxhash.xxh3_64_intdigest(np.ascontiguousarray(px).tobytes())


def matches(s, raw, samples):
    """samples: (h, w, ch) in coded values; back to stored order and checked against the raw frame's digest."""
    return raw_digest((samples.astype(np.int32) - s.offset).astype(s.dtype)) == raw


@functools.cache
def pinned(build, codec):
    """The codec's encoder and both decoders as ingest/tools.sh pins them, or Refused naming the one that is not."""
    if codec != "htj2k":
        aomenc = build / f"aom-{AOM}/bin/aomenc"
        aom = subprocess.run([aomenc, "--help"], capture_output=True, text=True).stdout if aomenc.exists() else ""
        if f"AV1 Encoder v{AOM}" not in aom:
            raise Refused(f"aomenc in {build} is not libaom {AOM}")
    if not (build / "openjph/lib/libopenjph.so.0.31.0").exists():
        raise Refused(f"ojph_compress in {build / 'openjph'} is not OpenJPH 0.31.0")
    lib = native(build)
    lib.decoder_versions.restype = ctypes.c_char_p
    if (got := lib.decoder_versions().decode()) != DECODERS:
        raise Refused(f"the in-process decoders are {got}, not {DECODERS} (ingest/coded-frames/build.sh)")
    return True


def frame_digest(px, wide):
    """XXH3-64 of a frame as decodeFrame hands it on: docs/FIXTURES.md §Frame digests."""
    signed = px.dtype.kind == "i"
    dt = ("<i2" if signed else "<u2") if wide else ("i1" if signed else "u1")
    return xxhash.xxh3_64_hexdigest(np.ascontiguousarray(px, dt).tobytes())


def write_y4m(path, frames, depth):
    """Grey as 4:2:0 with neutral chroma, which --monochrome drops."""
    h, w = frames[0].shape[:2]
    tag = "420" + ("" if depth == 8 else f"p{depth}")
    dt = "u1" if depth == 8 else "<u2"
    neutral = np.full(((h + 1) // 2, (w + 1) // 2), 1 << (depth - 1), dt)
    with open(path, "wb") as fh:
        fh.write(f"YUV4MPEG2 W{w} H{h} F25:1 Ip A1:1 C{tag}\n".encode())
        for px in frames:
            fh.write(b"FRAME\n" + b"".join(np.ascontiguousarray(q).tobytes() for q in (px[..., 0].astype(dt), neutral, neutral)))


class Shape(ctypes.Structure):
    _fields_ = [(f, ctypes.c_int32) for f in ("w", "h", "planes", "bits", "signed")]


@functools.cache
def native(build):
    lib = ctypes.CDLL(str(build / "payload/libdecode.so"))
    for f in (lib.av1_decode, lib.htj2k_decode):
        f.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(Shape)]
    return lib


def decoded(build, codec, data, cap):
    """One AV1 unit or HTJ2K codestream decoded alone, in-process: its samples h×w×c and their shape."""
    out, shape = np.empty(cap, np.int32), Shape()
    r = getattr(native(build), f"{codec}_decode")(data, len(data), out.ctypes.data, cap, ctypes.byref(shape))
    if r:
        raise Refused(f"{codec} decode failed ({r})")
    return out[:shape.h * shape.w * shape.planes].reshape(shape.h, shape.w, shape.planes), shape


def decode(build, unit, work=None):
    """One unit alone through dav1d: its coded planes (h×w×c) and the depth it decoded at."""
    px, shape = decoded(build, "av1", unit, 1 << 20)
    return px, shape.bits


def payload(header, frames):
    """header(16) · len[n] · frame[n]."""
    head = struct.pack("<BBBBB3xII", 1, header["bits"], header["depth"], header["split"], header["flags"],
                       header["offset"], len(frames))
    return head + b"".join(struct.pack("<I", len(f)) for f in frames) + b"".join(frames)


def htj2k(build, s, work, a, b, *_):
    """Frames [a, b) as the served codestream: a signed series coded shifted by 2^(B-1), then its SIZ
    marked signed (lab/scripts/sign_htj2k.py says why), and the codestream as written checked."""
    shift = 1 << (s.stored - 1) if s.signed else 0
    src, cs = work / ("in.pgm" if s.ch == 1 else "in.ppm"), work / "out.j2c"
    out = []
    for i in range(a, b):
        maxval, px = (1 << s.stored) - 1, s.frame(i)
        with open(src, "wb") as fh:
            fh.write(b"%s\n%d %d\n%d\n" % (b"P5" if s.ch == 1 else b"P6", s.w, s.h, maxval))
            fh.write((px.astype(np.int32) + shift).astype(">u2" if maxval > 255 else "u1").tobytes())
        subprocess.run([build / "openjph/bin/ojph_compress", "-i", src, "-o", cs, *HTJ2K_ARGS], check=True,
                       capture_output=True, env={"LD_LIBRARY_PATH": str(build / "openjph/lib")})
        data = bytearray(cs.read_bytes())
        if s.signed:
            for c in range(struct.unpack(">H", data[40:42])[0]):
                data[42 + 3 * c] |= 0x80
        back, shape = decoded(build, "htj2k", bytes(data), s.h * s.w * s.ch)
        if (shape.bits, shape.signed) != (s.stored, s.signed) or not matches(s, raw_digest(px), back + s.offset):
            raise Refused(f"frame {i} does not decode back to its source")
        out.append((i, bytes(data)))
    return out


def lossy_args(q, g, depth):
    """The AV1 lab's settings (lab/av1/profiles/bytes.py's aomenc_args, without alt-ref) at cq-level q, g frames a group."""
    group = ["--kf-max-dist=0"] if g == 1 else [f"--kf-min-dist={g}", f"--kf-max-dist={g}"]
    return ["--ivf", "--disable-warning-prompt", "--good", "--cpu-used=6", "--threads=1", "--passes=1", "--tune=psnr", "--end-usage=q",
            f"--cq-level={q}", f"--min-q={q}", f"--max-q={q}", "--deltaq-mode=0", "--aq-mode=0",
            "--denoise-noise-level=0", "--lag-in-frames=0", "--auto-alt-ref=0", *group, "--monochrome",
            "--profile=0", f"--bit-depth={depth}", f"--input-bit-depth={depth}"]


def cut(s):
    """Unsigned D over 10 is always coded as its depth cut: docs/av1/payload-format.md §Depth cut."""
    return not s.signed and s.stored > CUT_DEPTH


def lossy_header(s, q, g):
    """The payload header every frame of an optimal-quality series carries: grey of up to 10 bits after the offset at
    its own depth, or unsigned D over 10 as its depth cut's 10-bit codes; no split."""
    if s.ch != 1:
        raise Refused("optimal quality is grey only")
    if not (1 <= q <= MAX_Q and g >= 1):
        raise Refused(f"Q {q} and G {g}: Q is 1 to {MAX_Q} (Q 0 codes a lossless stream), G at least 1")
    if s.stored > MAX_BITS:
        raise Refused(f"{s.stored}-bit stored samples, over {MAX_BITS}")
    if cut(s):
        return dict(bits=CUT_DEPTH, depth=CUT_DEPTH, split=0, flags=0, offset=0)
    bits = max(1, int(s.hi + s.offset).bit_length())
    if bits > CUT_DEPTH:
        raise Refused(f"signed samples of {bits} bits after the offset: no optimal-quality form over {CUT_DEPTH} bits")
    return dict(bits=bits, depth=container(bits), split=0, flags=FLAG_SIGNED if s.signed else 0, offset=s.offset)


def depth_cut(v, d):
    """D-bit samples as their 10-bit codes, rounded half up: docs/av1/payload-format.md §Depth cut."""
    s = d - CUT_DEPTH
    return np.minimum((v + (1 << (s - 1))) >> s, (1 << CUT_DEPTH) - 1)


def keyframe(i, g):
    """The frame whose unit starts frame i's group: docs/av1/payload-format.md §Optimal quality."""
    return i - i % g


def lossy(build, s, work, a, b, q, g):
    """Frames [a, b), a starts a group: each group one encoder run, each frame decoded from its keyframe's unit on."""
    header = lossy_header(s, q, g)
    depth, y4m, ivf = header["depth"], work / "in.y4m", work / "out.ivf"
    coded_from = (lambda v: depth_cut(v, s.stored)) if cut(s) else (lambda v: v + s.offset)
    out = []
    for k in range(a, b, g):
        n = min(g, b - k)
        write_y4m(y4m, [coded_from(s.frame(i).astype(np.int32)) for i in range(k, k + n)], depth)
        subprocess.run([build / f"aom-{AOM}/bin/aomenc", "-q", "-o", ivf, f"--limit={n}", *lossy_args(q, g, depth), y4m],
                       check=True, capture_output=True)
        units = ivf_units(ivf)
        if len(units) != n:
            raise Refused(f"frames {k}–{k + n - 1}: {len(units)} units for {n} frames")
        for j in range(n):
            _, shape = decoded(build, "av1", b"".join(units[:j + 1]), s.h * s.w)
            if (shape.h, shape.w, shape.planes, shape.bits) != (s.h, s.w, 1, depth):
                raise Refused(f"frame {k + j} decoded from frame {k} as {shape.w}×{shape.h}×{shape.planes} at {shape.bits} bits")
            out.append((k + j, payload(header, [units[j]])))
    return out


CODECS = {"htj2k": htj2k, "lossy": lossy}


def chunk(job):
    """Frames [a, b) through the codec; the coded frames, or why not."""
    build, s, codec, *rest = job
    pinned(build, codec)
    with tempfile.TemporaryDirectory() as tmp:
        return CODECS[codec](build, s, Path(tmp), *rest)


def coded(build, s, n, codec, jobs, lossy=None):
    """Frames [0, n) of a series coded, every one checked, in frame order; Refused if any is not exact.
    `lossy` (q, g) codes optimal quality, codec "av1", whole groups to a worker."""
    if codec == "av1" and not lossy:
        raise Refused("lossless AV1 is the lab's: lab/av1/tools/lossless.py")
    g = lossy[1] if lossy else 1
    if lossy:
        lossy_header(s, *lossy)
    per = -(-n // jobs)
    per += -per % g
    piece = s.part if hasattr(s, "part") else lambda a, b: s
    work = [(build.resolve(), piece(i, min(i + per, n)), "lossy" if lossy else codec, i, min(i + per, n), *(lossy or ()))
            for i in range(0, n, per)]
    pinned(build.resolve(), codec)
    with ProcessPoolExecutor(jobs) as pool:
        return [x for part in pool.map(chunk, work) for x in part]


def digests(s, n):
    """`metadata.json`'s `digests` of an HTJ2K series: two bytes a sample over 8 bits stored."""
    return dict(algorithm="xxh3-64", frames=[frame_digest(s.frame(i), s.stored > 8) for i in range(n)])


def source_fingerprint(s, n, exact=None):
    """XXH3-64 over the source's frame digests as its HTJ2K series carries them (`exact`, else hashed): docs/av1/payload-format.md §Source fingerprint."""
    frames = exact or digests(s, n)["frames"]
    return xxhash.xxh3_64_hexdigest("".join(frames).encode())


def metadata(s, display):
    """An HTJ2K bundle's `metadata.json`: the series' `display` keys, then what its coded frames decide."""
    d = digests(s, s.n)
    return {"frameCount": s.n, **display, "min": s.lo, "max": s.hi, "codec": "htj2k",
            "digests": d, "sourceFingerprint": source_fingerprint(s, s.n, d["frames"])}
