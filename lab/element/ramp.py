#!/usr/bin/env python3
"""Every 8-bit level once, coded without loss at 8-bit full, 8-bit limited and 10-bit limited: what each engine's conversion
shows for each level, the coding taken out (docs/video-containers/evidence/element-colour-match.md §6).

usage: ramp.py OUT     writes OUT/ramp/<form>.mp4, .av1c, .obu, stored.grey and set.json, as range.py's OUT/uscine_crc1
"""
import json
import os
import sys

import numpy as np

import range as forms

FRAMES, CELL_W, CELL_H = 2, forms.W // 16, forms.H // 16


def ramp():
    """Level 16 * row + column in cell (row, column) of a 16 x 16 grid; the margin left at 0."""
    f = np.zeros((forms.H, forms.W), np.uint8)
    for level in range(256):
        r, c = divmod(level, 16)
        f[r * CELL_H:(r + 1) * CELL_H, c * CELL_W:(c + 1) * CELL_W] = level
    return f


if __name__ == "__main__":
    dest = os.path.join(sys.argv[1], "ramp")
    os.makedirs(dest, exist_ok=True)
    frames = [ramp()] * FRAMES
    np.stack(frames).tofile(os.path.join(dest, "stored.grey"))
    out = {}
    for bits, rng in [(8, "full"), (8, "limited"), (10, "limited")]:
        name = f"y{bits}-{rng}-desc"
        base = os.path.join(dest, name)
        decoded = forms.encode(frames, bits, rng, True, base, crf=0)
        if not (decoded == forms.codes(np.stack(frames), bits, rng)).all():
            sys.exit(f"{name}: crf 0 is not lossless here")
        b = open(base + ".mp4", "rb").read()
        found = {p: (o, s) for p, o, s in forms.boxes(b)}
        o, s = found[forms.CONTAINERS[-1] + "/av1C"]
        open(base + ".av1c", "wb").write(b[o + 8:o + s])
        out[name] = {"bits": bits, "range": rng, "described": True, "colr": None, "coded": name, "mp4_bytes": len(b)}
    json.dump({"set": "ramp", "width": forms.W, "height": forms.H, "frames": FRAMES, "cell": [CELL_W, CELL_H], "forms": out},
              open(os.path.join(dest, "set.json"), "w"), indent=1)
