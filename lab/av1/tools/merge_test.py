#!/usr/bin/env python3
"""Every sample of 8–16 bits, unsigned and signed, split at every k of 0–8 by lossless.py's plan and
merged back by its merge, is itself; and the optimized representation picks
the split-rule sweep's k at each depth 8–14; a signed source of ≤ 8 bits after its offset is
digested as its own values (docs/av1/payload-format.md §Built, *Corrected 2026-10-30*).

usage: merge_test.py   — exits 1 naming each wrong (bits, sign, k)
"""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import xxhash

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lossless  # noqa: E402
from ingest import Refused  # noqa: E402


def cell(bits, signed, split):
    lo = -(1 << (bits - 1)) if signed else 0
    v = np.arange(lo, lo + (1 << bits), dtype=np.int32).reshape(1, -1, 1)
    s = SimpleNamespace(ch=1, hi=int(v.max()), offset=-lo, signed=signed, frame=lambda i: v)
    try:
        header, streams = lossless.plan(s, "optimized", split)
    except Refused as e:
        return f"refused: {e}"
    header["offset"] = s.offset
    pictures = [plane(0) for _, _, plane in streams]
    if any(p.min() < 0 or p.max() >= 1 << depth for p, (depth, _, _) in zip(pictures, streams)):
        return "a stream holds a value its depth cannot"
    back = lossless.merge(header, pictures) - header["offset"]
    return None if np.array_equal(back, v) else "merged back wrong"


def main():
    got = {(b, sg, k): cell(b, sg, k) for b in range(8, 17) for sg in (False, True) for k in range(9)}
    refused = [c for c, why in got.items() if why and why.startswith("refused") and c[0] - c[2] > 12]
    wrong = [(c, why) for c, why in got.items() if why and c not in refused]
    for b, k, want in ((17, 5, "over 16"), (16, 9, "not 0 to 8"), (15, None, "no default layout over 14 bits")):
        why = cell(b, False, k)
        if not (why or "").startswith("refused") or want not in why:
            wrong.append(((b, False, k), f"not refused by name ({why})"))
    for b, want in {8: 0, 9: 0, 10: 2, 11: 2, 12: 2, 13: 3, 14: 2}.items():
        lo = 1 << (b - 1)
        s = SimpleNamespace(ch=1, hi=(1 << b) - 1 - lo, offset=lo, signed=False, frame=lambda i: np.zeros((1, 1, 1), np.int32))
        if (picked := lossless.plan(s, "optimized")[0]["split"]) != want:
            wrong.append(((b, False, None), f"the optimized rule picks k = {picked}, the split-rule sweep's is {want}"))
    for lo, hi in ((-10, 200), (0, 200), (-200, 0), (-200, -100), (-129, -100), (-128, 127)):
        v = np.arange(lo, hi + 1, dtype=np.int16).reshape(1, -1, 1)
        s = SimpleNamespace(ch=1, hi=hi, offset=max(0, -lo), signed=True, frame=lambda i: v)
        held = v.astype("i1" if lo >= -128 and hi <= 127 else "<i2")
        if lossless.digests(s, 1, split=0)["frames"][0] != xxhash.xxh3_64_hexdigest(held.tobytes()):
            wrong.append(((16, True, 0), f"{lo}…{hi}: the digest is not of its values in a type that holds them"))
    for (b, sg, k), why in wrong:
        print(f"{b}-bit {'signed' if sg else 'unsigned'} k={k}: {why}")
    print(f"writer's split and merge: {len(got) - len(refused) - len(wrong)}/{len(got) - len(refused)} cells exact, "
          f"{len(refused)} with a top over 12 bits refused by name, as are 17 bits, k = 9 and a default over 14 bits")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
