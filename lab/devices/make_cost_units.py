#!/usr/bin/env python3
"""The hardware cost probe's units: the DBT view's 4:2:0 form at six sizes, two frames each, its luma digests.

  usage: make_cost_units.py BUILD          writes lab/devices/hw-cost-units.json; BUILD is ingest/tools.sh's build

Each frame is a key frame at the view's settings (Q 8, G 1), 10-bit 4:2:0 with neutral chroma at full range
(docs/decode/hardware.md §20.4), decoded back by native dav1d, whose luma XXH3-64 the page checks the software arm against.
The samples are synthetic: a smooth field and seeded noise whose bytes a pixel sit near dbts_b1's view (§22.3).
"""
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import xxhash

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ingest/coded-frames"))
import ingest  # noqa: E402

SIZES = [(256, 256), (512, 512), (1024, 1024), (1280, 1664), (1920, 2496), (2560, 3328)]
FRAMES = 2
NOISE = 9.4
GREY420 = ["--color-primaries=bt709", "--transfer-characteristics=bt709", "--matrix-coefficients=bt709"]


def samples(w, h, seed):
    """A bright field falling off from one edge, with noise smoothed along rows: 10-bit, 0 to 1023."""
    y, x = np.mgrid[0:h, 0:w]
    field = 200 + 600 * np.exp(-(((x - 0.1 * w) / (0.9 * w)) ** 2 + ((y - h / 2) / (0.6 * h)) ** 2))
    noise = np.random.default_rng(seed).normal(0, NOISE, (h, w))
    noise = (noise + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 3
    return np.clip(np.rint(field + noise), 0, 1023).astype(np.int32)


def unit(build, work, w, h, k):
    y4m, ivf, yuv = work / "in.y4m", work / "out.ivf", work / "out.yuv"
    ingest.write_y4m(y4m, [samples(w, h, k)[..., None]], 10, "420")
    args = [a for a in ingest.lossy_args(8, 1, 10) if a != "--monochrome"] + GREY420
    subprocess.run([build / f"aom-{ingest.AOM}/bin/aomenc", "-q", "-o", ivf, "--limit=1", *args, y4m], check=True, capture_output=True)
    data = ingest.ivf_units(ivf)[0]
    subprocess.run([build / "dav1d/bin/dav1d", "-q", "-i", ivf, "-o", yuv, "--muxer", "yuv"], check=True, capture_output=True,
                   env={"LD_LIBRARY_PATH": str(build / "dav1d/lib")})
    out = np.fromfile(yuv, "<u2")
    luma, chroma = out[:w * h], out[w * h:]
    if out.size != w * h + 2 * ((w + 1) // 2) * ((h + 1) // 2) or np.any(chroma != 512):
        sys.exit(f"{w}x{h} frame {k}: dav1d does not return neutral 4:2:0")
    return dict(width=w, height=h, frame=k, bytes=len(data), unit=base64.b64encode(data).decode(),
                luma=xxhash.xxh3_64_hexdigest(luma.astype("<u2").tobytes()))


def main():
    build = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        units = [unit(build, Path(tmp), w, h, k) for w, h in SIZES for k in range(FRAMES)]
    out = dict(aom=ingest.AOM, q=8, g=1, noise=NOISE, units=units)
    (ROOT / "lab/devices/hw-cost-units.json").write_text(json.dumps(out) + "\n")
    for u in units:
        print(f"{u['width']}x{u['height']} frame {u['frame']}: {u['bytes']} B, {u['bytes'] / (u['width'] * u['height']):.4f} B a pixel")


if __name__ == "__main__":
    main()
