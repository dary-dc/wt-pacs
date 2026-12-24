"""An optimal-quality pair for run.sh's PAIR=1: the exact series (the frames run.sh wrote) and an AV1 depth-cut view of
synthetic grey at Q 24, G 8, by aomenc at the ingest's settings (`lossy_args` in ingest/coded-frames/ingest.py). The view's
pictures are not of the exact series' source: nothing here checks a picture. docs/client/evidence/breaks-by-cause.md §7

usage: pair.py RUN FRAMES WIDTH HEIGHT"""
import json
import struct
import subprocess
import sys
from pathlib import Path

Q, G, CUT = 24, 8, 10
FINGERPRINT = "0123456789abcdef"
AOMENC = ["--ivf", "--disable-warning-prompt", "--good", "--cpu-used=6", "--threads=1", "--passes=1", "--tune=psnr", "--end-usage=q",
          f"--cq-level={Q}", f"--min-q={Q}", f"--max-q={Q}", "--deltaq-mode=0", "--aq-mode=0", "--denoise-noise-level=0",
          "--lag-in-frames=0", "--auto-alt-ref=0", f"--kf-min-dist={G}", f"--kf-max-dist={G}", "--monochrome", "--profile=0",
          f"--bit-depth={CUT}", f"--input-bit-depth={CUT}"]


def units(ivf):
    raw, pos, out = ivf.read_bytes(), 32, []
    while pos < len(raw):
        n = int.from_bytes(raw[pos:pos + 4], "little")
        out.append(raw[pos + 12:pos + 12 + n])
        pos += 12 + n
    return out


def main():
    run, frames, width, height = Path(sys.argv[1]), *map(int, sys.argv[2:5])
    exact = json.loads((run / "metadata.json").read_text())
    common = {"width": width, "height": height, "channels": 1, "bitsStored": 16, "signed": False, "sourceFingerprint": FINGERPRINT}
    (run / "exact.metadata.json").write_text(json.dumps({**exact, **common}))
    view = {k: v for k, v in exact.items() if k != "digests"}
    (run / "view.metadata.json").write_text(json.dumps({**view, **common, "codec": "av1", "exactSeries": "exact",
                                                        "lossy": {"q": Q, "g": G, "depth": CUT, "bitsStored": 16}}))
    y4m, ivf = run / "view.y4m", run / "view.ivf"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=size={width}x{height}:rate=25",
                    "-frames:v", str(frames), "-pix_fmt", "yuv420p10le", "-strict", "-1", str(y4m)], check=True)
    subprocess.run(["aomenc", "-q", "-o", str(ivf), f"--limit={frames}", *AOMENC, str(y4m)], check=True)
    coded = units(ivf)
    if len(coded) != frames:
        sys.exit(f"{len(coded)} units for {frames} frames")
    # A group's first unit opens with its sequence header, after the temporal delimiter: a keyframe.
    if [i for i, u in enumerate(coded) if (u[2] == 0x0A) != (i % G == 0)]:
        sys.exit(f"keyframes not every {G} frames")
    out = run / "view-frames"
    out.mkdir(exist_ok=True)
    for i, unit in enumerate(coded):
        head = struct.pack("<BBBBB3xII", 1, CUT, CUT, 0, 0, 0, 1)
        (out / f"{i:03d}.av1").write_bytes(head + struct.pack("<I", len(unit)) + unit)


if __name__ == "__main__":
    main()
