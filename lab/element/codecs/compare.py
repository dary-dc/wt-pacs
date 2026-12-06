#!/usr/bin/env python3
"""HEVC's and H.264's bytes against AV1's at AV1's PSNR for Q 8, 16 and 24, per clip and effort; SSIM and noise ratio beside.

  python3 lab/element/codecs/compare.py rows/<date>.jsonl
"""
import json, math, sys
from collections import defaultdict


def at(points, psnr, key):
    """Linear in log bytes (and in SSIM, noise ratio) between the two sweep points that bracket psnr; None outside."""
    pts = sorted(points, key=lambda r: r["psnr"])
    for lo, hi in zip(pts, pts[1:]):
        if lo["psnr"] <= psnr <= hi["psnr"]:
            t = (psnr - lo["psnr"]) / (hi["psnr"] - lo["psnr"])
            if key == "bytes":
                return math.exp(math.log(lo["bytes"]) * (1 - t) + math.log(hi["bytes"]) * t)
            return lo[key] * (1 - t) + hi[key] * t
    return None


def main(path):
    arms = defaultdict(list)
    for line in open(path):
        r = json.loads(line)
        arms[r["clip"], r["effort"], r["codec"]].append(r)
    print("| clip | effort | AV1 Q | PSNR dB | AV1 bytes/frame | HEVC ÷ AV1 | H.264 ÷ AV1 | SSIM AV1, HEVC, H.264 | noise ratio AV1, HEVC, H.264 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    totals = defaultdict(lambda: [0.0, 0.0, 0.0])
    for (clip, effort, codec), rows in sorted(arms.items()):
        if codec != "av1":
            continue
        for q in (8, 16, 24):
            a = next(r for r in rows if r["q"] == q)
            p = a["psnr"]
            hevc, h264 = arms[clip, effort, "hevc"], arms[clip, effort, "h264"]
            b = [at(x, p, "bytes") for x in (hevc, h264)]
            s = [at(x, p, "ssim") for x in (hevc, h264)]
            n = [at(x, p, "noise_ratio") for x in (hevc, h264)]
            fmt = lambda v, f: "—" if v is None else format(v, f)
            print(f"| {clip} | {effort} | {q} | {p:.2f} | {a['bytes'] / a['frames']:.0f} | "
                  f"{fmt(b[0] and b[0] / a['bytes'], '.2f')} | {fmt(b[1] and b[1] / a['bytes'], '.2f')} | "
                  f"{a['ssim']:.4f}, {fmt(s[0], '.4f')}, {fmt(s[1], '.4f')} | "
                  f"{a['noise_ratio']:.2f}, {fmt(n[0], '.2f')}, {fmt(n[1], '.2f')} |")
            if None not in b:
                t = totals[effort, q]
                t[0], t[1], t[2] = t[0] + a["bytes"], t[1] + b[0], t[2] + b[1]
    print()
    print("| effort | AV1 Q | three clips: HEVC ÷ AV1 | H.264 ÷ AV1 |")
    print("| --- | --- | --- | --- |")
    for (effort, q), (a, h5, h4) in sorted(totals.items()):
        print(f"| {effort} | {q} | {h5 / a:.2f} | {h4 / a:.2f} |")


if __name__ == "__main__":
    main(sys.argv[1])
