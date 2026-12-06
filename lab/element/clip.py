#!/usr/bin/env python3
"""A numbered synthetic AV1 clip as fragmented MP4: docs/video-containers/evidence/element-step.md §1."""
import os
import subprocess
import sys

W, H, FRAMES, RATE = 552, 420, 64, 32
BITS, BLOCK_W, BLOCK_H, PITCH, TOP = 8, 64, 48, 68, 8


def luma(k, number):
    rows = []
    for y in range(H):
        rows.append(bytes((((x + y + 4 * k) * 2) % 160 + 48) for x in range(W)))
    frame = bytearray(b"".join(rows))
    for row, value in ((0, number), (1, ~number & 0xFF)):
        for bit in range(BITS):
            v = 235 if value >> (BITS - 1 - bit) & 1 else 16
            x0, y0 = 4 + bit * PITCH, TOP + row * (BLOCK_H + 8)
            for y in range(y0, y0 + BLOCK_H):
                frame[y * W + x0:y * W + x0 + BLOCK_W] = bytes([v]) * BLOCK_W
    return bytes(frame)


def y4m(plant):
    out = [f"YUV4MPEG2 W{W} H{H} F{RATE}:1 Ip A1:1 C420jpeg XYSCSS=420JPEG\n".encode()]
    chroma = bytes([128]) * (W // 2 * H // 2 * 2)
    for k in range(FRAMES):
        out += [b"FRAME\n", luma(k, k + 1 if k == plant else k), chroma]
    return b"".join(out)


def encode(g, path, plant):
    group = ["-g", "1"] if g == 1 else ["-g", str(g), "-keyint_min", str(g)]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "yuv4mpegpipe", "-i", "-", "-c:v", "libaom-av1",
                    "-cpu-used", "6", "-crf", "8", "-b:v", "0", "-lag-in-frames", "0", "-auto-alt-ref", "0",
                    "-aq-mode", "0", "-denoise-noise-level", "0", "-threads", "1", *group, "-pix_fmt", "yuv420p",
                    "-video_track_timescale", "16384", path + ".flat.mp4"], input=y4m(plant), check=True)
    # One fragment a frame; Chromium 158's MSE refuses the same fragments when written by frag_every_frame at encode time.
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path + ".flat.mp4", "-c", "copy", "-movflags",
                    "+empty_moov+default_base_moof+frag_keyframe", "-frag_duration", "1", path], check=True)
    os.remove(path + ".flat.mp4")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4) or len(sys.argv) == 4 and sys.argv[2] != "--plant":
        sys.exit("usage: clip.py OUT [--plant K]   (--plant: frame K carries K + 1's number, us-element.md §6 cell S)")
    out, plant = sys.argv[1], int(sys.argv[3]) if len(sys.argv) == 4 else None
    os.makedirs(out, exist_ok=True)
    for g in (1, 8, 16):
        encode(g, f"{out}/g{g}.mp4", plant)
