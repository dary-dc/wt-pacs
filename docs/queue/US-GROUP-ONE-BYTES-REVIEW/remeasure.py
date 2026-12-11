#!/usr/bin/env python3
"""US-GROUP-ONE-BYTES-REVIEW: re-code a set at Q 8 over G, one aomenc run a group, flags typed from
docs/av1/encoder-settings.md §2 (not imported from the ingest); print bytes and keyframe positions.
usage: remeasure.py AOMENC DATA SET G [G ...]"""
import json, struct, subprocess, sys, tempfile
from pathlib import Path

aomenc, data, name, gs = sys.argv[1], Path(sys.argv[2]), sys.argv[3], [int(g) for g in sys.argv[4:]]
meta = json.loads((data / name / "metadata.json").read_text())
h, w, n = meta["height"], meta["width"], meta["frameCount"]
frames = [(data / name / f"{i:03d}.raw").read_bytes() for i in range(n)]
assert all(len(f) == h * w for f in frames)
chroma = bytes([128]) * (((h + 1) // 2) * ((w + 1) // 2))

def flags(q, g):
    kf = ["--kf-max-dist=0"] if g == 1 else [f"--kf-min-dist={g}", f"--kf-max-dist={g}"]
    return ["--ivf", "--good", "--cpu-used=6", "--threads=1", "--passes=1", "--tune=psnr", "--end-usage=q",
            f"--cq-level={q}", f"--min-q={q}", f"--max-q={q}", "--deltaq-mode=0", "--aq-mode=0",
            "--denoise-noise-level=0", "--lag-in-frames=0", "--auto-alt-ref=0", *kf, "--monochrome",
            "--profile=0", "--bit-depth=8", "--input-bit-depth=8", "--disable-warning-prompt", "-q"]

def ivf(path):
    b = path.read_bytes()
    pos, out = struct.unpack_from("<H", b, 6)[0], []
    while pos < len(b):
        size = struct.unpack_from("<I", b, pos)[0]
        out.append(b[pos + 12:pos + 12 + size]); pos += 12 + size
    return out

def is_key(unit):
    pos = 0
    while pos < len(unit):
        hdr = unit[pos]; kind = (hdr >> 3) & 15; pos += 1 + ((hdr >> 2) & 1)
        size = shift = 0
        while True:
            byte = unit[pos]; pos += 1; size |= (byte & 127) << shift; shift += 7
            if not byte & 128: break
        if kind in (3, 6):
            return unit[pos] >> 7 == 0 and (unit[pos] >> 5) & 3 == 0
        pos += size
    raise ValueError

for g in gs:
    units = []
    with tempfile.TemporaryDirectory() as t:
        y4m, out = Path(t) / "in.y4m", Path(t) / "out.ivf"
        for k in range(0, n, g):
            grp = frames[k:k + g]
            with open(y4m, "wb") as fh:
                fh.write(f"YUV4MPEG2 W{w} H{h} F25:1 Ip A1:1 C420 XCOLORRANGE=FULL\n".encode())
                for f in grp:
                    fh.write(b"FRAME\n" + f + chroma + chroma)
            subprocess.run([aomenc, "-o", str(out), f"--limit={len(grp)}", *flags(8, g), str(y4m)], check=True, capture_output=True)
            got = ivf(out); assert len(got) == len(grp); units += got
    keys = [i for i, u in enumerate(units) if is_key(u)]
    print(json.dumps(dict(set=name, g=g, q=8, bytes=sum(map(len, units)), keys_ok=keys == list(range(0, n, g)),
                          key_bytes=sum(len(units[i]) for i in keys))), flush=True)
