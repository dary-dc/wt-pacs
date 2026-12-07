#!/usr/bin/env python3
"""Grey ramps for drawn.mjs: every level of 8 and 10 bits, 4:2:0 neutral chroma and 4:0:0, full range, lossless AV1 in IVF, and the same as fragmented MP4 for the video element.

usage: drawn_clips.py OUT [ROWS]   (ffmpeg with libaom-av1); ROWS 64, at least 96 for a phone's hardware decoder
Frame k is the ramp shifted by k levels, so every frame differs and each pixel's level is known: (x + k) mod levels.
"""
import struct
import subprocess
import sys
from pathlib import Path

FRAMES, ROWS, RATE, GROUP = 16, 64, 32, 8


def ramp(levels, k, rows):
    row = [(x + k) % levels for x in range(levels)]
    return (bytes(row) if levels == 256 else b"".join(struct.pack("<H", v) for v in row)) * rows


def main():
    out, rows = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else ROWS
    out.mkdir(parents=True, exist_ok=True)
    for depth, levels, grey in ((8, 256, "gray"), (10, 1024, "gray10le")):
        raw = b"".join(ramp(levels, k, rows) for k in range(FRAMES))
        for form, pix in (("420", "yuv420p" if depth == 8 else "yuv420p10le"), ("400", grey)):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", grey, "-s", f"{levels}x{rows}",
                            "-r", str(RATE), "-i", "-", "-vf", f"scale=in_range=full:out_range=full,format={pix}", "-color_range", "pc", "-colorspace", "bt709",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libaom-av1", "-aom-params", "lossless=1",
                            "-g", str(GROUP), "-cpu-used", "8", "-f", "ivf", str(out / f"r{depth}_{form}.ivf")],
                           input=raw, check=True)
            ivf = out / f"r{depth}_{form}.ivf"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ivf), "-c", "copy", "-movflags", "frag_every_frame+empty_moov+default_base_moof",
                            str(ivf.with_suffix(".mp4"))], check=True)


if __name__ == "__main__":
    main()
