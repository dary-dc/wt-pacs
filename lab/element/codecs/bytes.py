#!/usr/bin/env python3
"""AV1, HEVC and H.264 on the sound ultrasound clips at G 8, low delay: bytes, PSNR, SSIM, noise ratio per quantizer.

  AOMENC=.../aomenc DATA=lab/av1/data python3 lab/element/codecs/bytes.py rows/<date>.jsonl
Protocol: docs/video-containers/evidence/hevc-and-h264-beside-av1.md §1.
"""
import json, math, os, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

W, H, PAD_H, FPS, G = 552, 421, 422, 32, 8
CLIPS = ("uscine_crc1", "uscine_crc2", "uscine_crc3")
AV1_Q = (2, 4, 6, 8, 12, 16, 24, 32, 40, 48)
QP = (2, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40)


def frames(clip):
    d = Path(os.environ.get("DATA", "lab/av1/data")) / clip
    return np.stack([np.fromfile(f, np.uint8).reshape(H, W) for f in sorted(d.glob("*.raw"))])


def write_y4m(y, path):
    padded = np.concatenate([y, y[:, -1:, :]], axis=1)
    chroma = np.full((PAD_H // 2) * (W // 2), 128, np.uint8).tobytes()
    with open(path, "wb") as f:
        f.write(f"YUV4MPEG2 W{W} H{PAD_H} F{FPS}:1 Ip A1:1 C420jpeg XCOLORRANGE=FULL\n".encode())
        for p in padded:
            f.write(b"FRAME\n" + p.tobytes() + chroma + chroma)


def av1(y4m, out, q, slow):
    # ingest/coded-frames/ingest.py lossy_args at G 8, 4:2:0 instead of --monochrome
    args = ["--ivf", "--disable-warning-prompt", "--good", f"--cpu-used={3 if slow else 6}", "--threads=1", "--passes=1",
            "--tune=psnr", "--end-usage=q", f"--cq-level={q}", f"--min-q={q}", f"--max-q={q}", "--deltaq-mode=0",
            "--aq-mode=0", "--denoise-noise-level=0", "--lag-in-frames=0", "--auto-alt-ref=0", f"--kf-min-dist={G}",
            f"--kf-max-dist={G}", "--profile=0", "--bit-depth=8", "--input-bit-depth=8"]
    subprocess.run([os.environ["AOMENC"], *args, "-o", out, y4m], check=True, capture_output=True)


def x26x(codec, y4m, out, qp, slow):
    common = f"qp={qp}:keyint={G}:min-keyint={G}:bframes=0:rc-lookahead=0:aq-mode=0"
    if codec == "hevc":
        enc = ["-c:v", "libx265", "-x265-params", common + ":scenecut=0:range=full:frame-threads=1:pools=1", "-f", "hevc"]
    else:
        enc = ["-c:v", "libx264", "-x264-params", common + ":scenecut=0:range=pc:threads=1", "-profile:v", "high", "-f", "h264"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", y4m, "-preset", "slower" if slow else "medium", "-tune", "psnr",
                    *enc, out], check=True, capture_output=True)


def payload_bytes(codec, path):
    data = Path(path).read_bytes()
    if codec != "av1":
        return len(data)
    n, at = 0, 32
    while at < len(data):
        size = struct.unpack_from("<I", data, at)[0]
        n, at = n + size, at + 12 + size
    return n


def decode(codec, path, count):
    dec = ["-c:v", "libdav1d"] if codec == "av1" else []
    raw = subprocess.run(["ffmpeg", "-v", "error", *dec, "-i", path, "-f", "rawvideo", "-"], check=True,
                         capture_output=True).stdout
    size = W * PAD_H * 3 // 2
    assert len(raw) == count * size, (path, len(raw), count * size)
    out = np.frombuffer(raw, np.uint8).reshape(count, size)
    y = out[:, : W * PAD_H].reshape(count, PAD_H, W)[:, :H]
    uv = out[:, W * PAD_H:]
    return y, int(np.abs(uv.astype(np.int16) - 128).max())


def laplace6(f):
    # the 3 x 3 Laplacian difference of docs/av1/noise-ratio.md; dividing by 6 keeps white noise's sigma
    f = f.astype(np.float64)
    k = (f[:-2, :-2] - 2 * f[:-2, 1:-1] + f[:-2, 2:] - 2 * f[1:-1, :-2] + 4 * f[1:-1, 1:-1] - 2 * f[1:-1, 2:]
         + f[2:, :-2] - 2 * f[2:, 1:-1] + f[2:, 2:])
    return k / 6


def ssim(a, b):
    # 8 x 8 windows at stride 4, K1 0.01 and K2 0.03 for 8 bits
    a, b = a.astype(np.float64), b.astype(np.float64)
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2

    def win(f):
        s = np.lib.stride_tricks.sliding_window_view(f, (8, 8))[::4, ::4]
        return s.mean(axis=(-1, -2))

    mx, mz = win(a), win(b)
    vx, vz, cov = win(a * a) - mx * mx, win(b * b) - mz * mz, win(a * b) - mx * mz
    return float(np.mean((2 * mx * mz + c1) * (2 * cov + c2) / ((mx * mx + mz * mz + c1) * (vx + vz + c2))))


def measure(src, dec):
    psnr, ss, ratio = [], [], []
    for s, d in zip(src, dec):
        mse = np.mean((s.astype(np.float64) - d) ** 2)
        psnr.append(99.0 if mse == 0 else 10 * math.log10(255 ** 2 / mse))
        ss.append(ssim(s, d))
        sigma = math.sqrt(math.pi / 2) * np.mean(np.abs(laplace6(s)))
        e_n = math.sqrt(np.mean(laplace6(d.astype(np.float64) - s) ** 2))
        ratio.append(e_n / sigma)
    return dict(psnr=float(np.mean(psnr)), ssim=float(np.mean(ss)), noise_ratio=float(np.mean(ratio)))


def cell(tmp, clip, src, codec, q, slow):
    y4m = f"{tmp}/{clip}.y4m"
    out = f"{tmp}/{clip}-{codec}-{q}-{int(slow)}.bin"
    (av1(y4m, out, q, slow) if codec == "av1" else x26x(codec, y4m, out, q, slow))
    dec, chroma = decode(codec, out, len(src))
    row = dict(clip=clip, codec=codec, effort="slow" if slow else "default", q=q, frames=len(src),
               bytes=payload_bytes(codec, out), chroma_max_dev=chroma, **measure(src, dec))
    os.remove(out)
    return row


def main(path):
    jobs = []
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(os.cpu_count()) as pool, open(path, "w") as rows:
        for clip in CLIPS:
            src = frames(clip)
            write_y4m(src, f"{tmp}/{clip}.y4m")
            for slow in (False, True):
                jobs += [pool.submit(cell, tmp, clip, src, "av1", q, slow) for q in AV1_Q]
                jobs += [pool.submit(cell, tmp, clip, src, c, qp, slow) for c in ("hevc", "h264") for qp in QP]
        for j in jobs:
            row = j.result()
            rows.write(json.dumps(row) + "\n")
            rows.flush()
            print(row["clip"], row["codec"], row["effort"], row["q"], row["bytes"], f"{row['psnr']:.2f}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
