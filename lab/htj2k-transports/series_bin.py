#!/usr/bin/env python3
"""OUT/coded's frames as the media stream carries them, for the HTTP arms: OUT/series.bin, every frame's envelope in
frame order, and OUT/series.index.json, each frame's [offset, length] in it and the digests the client checks.
Refuses a codestream the bundle does not hold in order, and a series whose sizes are not the protocol's (§9).

usage: series_bin.py OUT
"""
import json
import struct
import sys
from pathlib import Path

# docs/transport/evidence/exact-frames-under-loss.md §9.
FIRST_16_BYTES = 34_277_351
FRAME_40_BYTES = 2_123_432


def envelope(index, codestream):
    """docs/WIRE.md §The envelope: [4B BE envelope_len = 4 + codestream][4B BE display index][codestream]."""
    return struct.pack(">II", 4 + len(codestream), index) + codestream


def sizes_are(frames, head):
    return sum(len(f) + head for f in frames[:16]) == FIRST_16_BYTES and len(frames[40]) + head == FRAME_40_BYTES


def main():
    out = Path(sys.argv[1])
    meta = json.loads((out / "coded/metadata.json").read_text())
    frames = [(out / f"coded/{i:03d}.htj2k").read_bytes() for i in range(meta["frameCount"])]
    if sizes_are(frames, 0):
        counted = "codestream bytes"
    elif sizes_are(frames, 8):
        counted = "envelope bytes"
    else:
        sys.exit(f"§9's sizes match neither the codestreams nor the envelopes: frames 0-15 {sum(map(len, frames[:16]))} B, "
                 f"frame 40 {len(frames[40])} B as codestreams; §9 says {FIRST_16_BYTES} and {FRAME_40_BYTES}")
    bundle = (out / "series.sbnd").read_bytes()
    at = 0
    for i, f in enumerate(frames):
        at = bundle.find(f, at)
        if at < 0:
            sys.exit(f"frame {i}'s codestream is not in series.sbnd after frame {i - 1}'s")
        at += len(f)
    ranges, offset = [], 0
    with open(out / "series.bin", "wb") as bin_:
        for i, f in enumerate(frames):
            e = envelope(i, f)
            bin_.write(e)
            ranges.append([offset, len(e)])
            offset += len(e)
    index = {"frameCount": len(frames), "ranges": ranges, "digests": meta["digests"]}
    (out / "series.index.json").write_text(json.dumps(index) + "\n")
    print(f"series.bin: {len(frames)} envelopes, {offset} B; §9's sizes are {counted}")


if __name__ == "__main__":
    main()
