"""An optimal-quality pair for run.sh's PAIR=1: the exact series (the frames run.sh wrote) and an AV1 depth-cut view of
synthetic grey at Q 24, G 8, through ffmpeg's libaom. The view's pictures are not of the exact series' source: nothing
here checks a picture. docs/client/evidence/breaks-by-cause.md §7

usage: pair.py RUN FRAMES WIDTH HEIGHT"""
import json
import struct
import subprocess
import sys
from pathlib import Path

Q, G, CUT = 24, 8, 10
FINGERPRINT = "0123456789abcdef"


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
    ivf = run / "view.ivf"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=size={width}x{height}:rate=25",
                    "-frames:v", str(frames), "-pix_fmt", "gray10le", "-c:v", "libaom-av1", "-crf", str(Q), "-b:v", "0",
                    "-g", str(G), "-keyint_min", str(G), "-lag-in-frames", "0", "-auto-alt-ref", "0", "-cpu-used", "6",
                    "-threads", "1", "-f", "ivf", str(ivf)], check=True)
    coded = units(ivf)
    if len(coded) != frames:
        sys.exit(f"{len(coded)} units for {frames} frames")
    out = run / "view-frames"
    out.mkdir(exist_ok=True)
    for i, unit in enumerate(coded):
        head = struct.pack("<BBBBB3xII", 1, CUT, CUT, 0, 0, 0, 1)
        (out / f"{i:03d}.av1").write_bytes(head + struct.pack("<I", len(unit)) + unit)


if __name__ == "__main__":
    main()
