#!/usr/bin/env python3
"""Cell M17's bundles (docs/phone-rows/next-round.md §Decode-option cells): a set's middle frames as the served
lossless HTJ2K, SET-middle.htj2k.sbnd, and as irreversible HTJ2K at base step DELTA, SET-middle.lossy.sbnd, the same
coding settings but the transform. Lossless digests come from the source; lossy ones from the client's
OpenJPH-WASM in node, since native and WASM decodes of a lossy frame differ (docs/decode/mobile/htj2k-lossy.md §5).

usage: make_lossy_bundles.py BUILD SET_DIR OUT [--frames 16] [--delta 16] [--pack target/release/pack-series]
       BUILD holds ingest/tools.sh's openjph; SET_DIR is lab/av1/fetch_data.sh's (dbts_b1 for the cell).
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ingest/coded-frames"))
sys.path.insert(0, str(ROOT / "lab/av1"))
import ingest  # noqa: E402
import size  # noqa: E402

LOSSY = ["-reversible", "false"]


def ojph(build, tool, *args):
    subprocess.run([build / f"openjph/bin/{tool}", *args], check=True, capture_output=True,
                   env={"LD_LIBRARY_PATH": str(build / "openjph/lib")})


def code(build, s, i, args, work):
    """Frame i as one codestream with `args`, and its samples decoded back by ojph_expand."""
    src, cs, back = work / "in.pgm", work / "f.j2c", work / "out.pgm"
    with open(src, "wb") as fh:
        fh.write(b"P5\n%d %d\n%d\n" % (s.w, s.h, (1 << s.stored) - 1))
        fh.write(s.frame(i).astype(">u2" if s.stored > 8 else "u1").tobytes())
    ojph(build, "ojph_compress", "-i", src, "-o", cs, *args)
    ojph(build, "ojph_expand", "-i", cs, "-o", back)
    samples = np.frombuffer(back.read_bytes()[-s.w * s.h * (2 if s.stored > 8 else 1):], ">u2" if s.stored > 8 else "u1")
    return cs.read_bytes(), samples.reshape(s.h, s.w, 1)


def write(out, frames, meta):
    out.mkdir(parents=True, exist_ok=True)
    for k, data in enumerate(frames):
        (out / f"{k:03d}.htj2k").write_bytes(data)
    (out / "metadata.json").write_text(json.dumps(meta, indent=1) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build", type=Path)
    ap.add_argument("set_dir", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--frames", type=int, default=16)
    ap.add_argument("--delta", type=float, default=16)
    ap.add_argument("--pack", type=Path, default=ROOT / "target/release/pack-series")
    a = ap.parse_args()
    s = size.Set(a.set_dir)
    if s.signed or s.ch != 1:
        sys.exit(f"{s.name}: unsigned grey sets only")
    first = (s.n - a.frames) // 2
    picked = range(first, first + a.frames)
    qstep = ["-qstep", f"{a.delta / (1 << s.stored):.10f}"]
    lossless, lossy = [], []
    with tempfile.TemporaryDirectory() as t:
        for i in picked:
            data, back = code(a.build, s, i, ingest.HTJ2K_ARGS, Path(t))
            if not ingest.matches(s, ingest.raw_digest(s.frame(i)), back):
                sys.exit(f"{s.name}: frame {i} does not decode back to its source; nothing packed")
            lossless.append(data)
            lossy.append(code(a.build, s, i, ingest.HTJ2K_ARGS[:-2] + LOSSY + qstep, Path(t))[0])
    meta = json.loads((a.set_dir / "metadata.json").read_text())
    meta.pop("framesSha256", None)
    meta.update(frameCount=a.frames, excerpt=dict(set=s.name, first=first, delta=a.delta))
    two = s.stored > 8
    sets = {"htj2k": (lossless, dict(meta, digests=dict(algorithm="xxh3-64", frames=[ingest.frame_digest(s.frame(i), two) for i in picked])))}
    sets["lossy"] = (lossy, dict(meta, digests=dict(algorithm="xxh3-64", frames=[], of="openjph-wasm")))
    for kind, (frames, m) in sets.items():
        work = a.out / f".work/{kind}"
        write(work, frames, m)
        if kind == "lossy":
            subprocess.run(["node", ROOT / "lab/devices/wasm_digests.mjs", work], check=True)
        bundle = a.out / f"{s.name}-middle.{kind}.sbnd"
        subprocess.run([a.pack, "--metadata", work / "metadata.json", "--frames", work, "--output", bundle], check=True)
        print(f"{bundle.name}: {a.frames} frames from {first}, {sum(map(len, frames))} B")
    shutil.rmtree(a.out / ".work")


if __name__ == "__main__":
    main()
