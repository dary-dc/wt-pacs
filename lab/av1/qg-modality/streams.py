#!/usr/bin/env python3
"""Each coded cell's units as one file for the browser, with native dav1d's luma hashed per frame, and as a 32 frames/s
fragmented MP4 for the element: decode.mjs and element.mjs read them.

usage: streams.py BUILD WORK OUT_DIR CODED.jsonl ...
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coded import ivf, luma, units  # noqa: E402

RATE = 32


def mp4(src, path):
    flat = path.with_suffix(".flat.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-c", "copy", "-video_track_timescale", "16384", flat],
                   check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", flat, "-c", "copy", "-movflags",
                    "+empty_moov+default_base_moof+frag_keyframe", "-frag_duration", "1", path], check=True)
    flat.unlink()


def main():
    build, work, out = (Path(p).resolve() for p in sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    index = {}
    for rows in sys.argv[4:]:
        for r in map(json.loads, open(rows)):
            if r["kind"] != "cell":
                continue
            tag = f'{r["set"]}-q{r["q"]}-g{r["g"]}-{r["layout"]}'
            src = work / tag
            n = len(r["units"])
            us = units(src, n)
            meta = json.loads((src / "metadata.json").read_text())
            w, h = meta["width"], meta["height"]
            (out / f"{tag}.bin").write_bytes(b"".join(us))
            ivf(src / "all.ivf", us, w, h, RATE)
            dec = src / "dec.y4m"
            subprocess.run([build / "dav1d/bin/dav1d", "-q", "--threads=1", "-i", src / "all.ivf", "-o", dec], check=True)
            shape = type("S", (), dict(n=n, h=h, w=w))
            dt = "u1" if r["depth"] == 8 else "<u2"
            hashes = [hashlib.sha256(np.ascontiguousarray(p, dt).tobytes()).hexdigest() for p in luma(dec, shape, r["depth"])]
            dec.unlink()
            if r["layout"] == "420":
                mp4(src / "all.ivf", out / f"{tag}.mp4")
            index[tag] = dict(set=r["set"], q=r["q"], g=r["g"], layout=r["layout"], depth=r["depth"], width=w, height=h,
                              file=f"{tag}.bin", sizes=[len(u) for u in us], hashes=hashes)
            print(tag, n, "frames", sum(len(u) for u in us), "B", flush=True)
    (out / "streams.json").write_text(json.dumps(index) + "\n")


if __name__ == "__main__":
    main()
