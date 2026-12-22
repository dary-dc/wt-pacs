#!/usr/bin/env python3
"""A synthetic DICOM series through from_dicom.py to OUT.sbnd, each frame read back out of the bundle, decoded and
compared with the samples the object was written from — the encoder's input, not the ingest's reader.

usage: from_dicom.py's BUILD, pack-series built --release:  python3 ingest/from-dicom/end_to_end_test.py BUILD
"""
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import xxhash

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "coded-frames"))
import ingest  # noqa: E402
import from_dicom_test as t  # noqa: E402


def frames(sbnd):
    """The bundle's frames in index order: series-bundle's header (magic, version, metadata length, n), then (offset, length) each."""
    b = sbnd.read_bytes()
    n = struct.unpack_from("<4sIII", b)[3]
    return [b[o:o + length] for o, length in (struct.unpack_from("<QI", b, 16 + 12 * i) for i in range(n))]


def through(build, work, name, px, **tags):
    """px n×h×w×ch as an object of `tags`, ingested; whether every frame comes back out of the bundle as written."""
    src = t.save(t.obj(px, **tags), work / f"{name}.dcm")
    out = work / f"{name}.sbnd"
    run = subprocess.run([sys.executable, HERE / "from_dicom.py", build, src, out, "--jobs", "2"],
                         capture_output=True, text=True)
    if run.returncode:
        return f"from_dicom.py failed: {run.stderr.strip()}"
    meta = json.loads(out.with_suffix(".metadata.json").read_text())
    got = frames(out)
    n, h, w, ch = px.shape
    if (len(got), meta["frameCount"], meta["width"], meta["height"]) != (n, n, w, h):
        return f"{len(got)} frames, metadata {meta['frameCount']} of {meta['width']}×{meta['height']}"
    same = sum(np.array_equal(ingest.decoded(build, "htj2k", f, h * w * ch)[0], px[i]) for i, f in enumerate(got))
    return f"{same}/{n} frames as written"


def fingerprint(px, dtype="<i2"):
    """XXH3-64 over each frame's XXH3-64 hex digest in order, its samples as stored, two bytes each over 8 bits."""
    each = [xxhash.xxh3_64_hexdigest(np.ascontiguousarray(f, dtype).tobytes()) for f in px]
    return xxhash.xxh3_64_hexdigest("".join(each).encode())


def failed_pack(build, work, px):
    """A pack refused at its last step, the rename (a directory holds the name): what it left beside the name."""
    src = t.save(t.obj(px), work / "refused.dcm")
    out = work / "refused.sbnd"
    out.mkdir()
    run = subprocess.run([sys.executable, HERE / "from_dicom.py", build, src, out],
                         capture_output=True, text=True)
    left = sorted(p.name for p in work.iterdir() if p.name.startswith("refused.") and p.suffix != ".dcm")
    return run.returncode != 0 and "nothing written" in run.stderr, left


def main():
    build = Path(sys.argv[1]).resolve()
    rng = np.random.default_rng(7)
    ct = rng.integers(-2048, 2048, (3, 24, 32, 1))
    ct[0, 0, :4, 0] = [-2048, -1, 0, 2047]
    rgb = rng.integers(0, 256, (2, 16, 24, 3))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        said = through(build, work, "ct", ct, signed=True, modality="CT")
        t.check(said == "3/3 frames as written", f"test_signed_ct: 12-bit signed CT out of the bundle ({said})")
        said = through(build, work, "rgb", rgb, bits=8, stored=8, photometric="RGB", modality="XC")
        t.check(said == "2/2 frames as written", f"test_rgb: 8-bit RGB out of the bundle ({said})")
        got = json.loads((work / "ct.metadata.json").read_text()).get("sourceFingerprint")
        t.check(got == fingerprint(ct), f"test_source_fingerprint: the signed CT's source fingerprint ({got}, want {fingerprint(ct)})")
        narrow = rng.integers(-100, 128, (2, 16, 24, 1))
        through(build, work, "s8", narrow, bits=8, stored=8, signed=True, modality="OT")
        got = json.loads((work / "s8.metadata.json").read_text()).get("sourceFingerprint")
        t.check(got == fingerprint(narrow, "i1"), f"test_source_fingerprint_8_bit: a one-byte source's fingerprint over one byte a sample ({got})")
        said, left = failed_pack(build, work, ct & 0x7FF)
        t.check(said and left == ["refused.sbnd"],
                f"test_failed_pack: refused as nothing written, no sidecar, no partial ({said}, {left})")
    sys.exit(1 if t.failed else 0)


if __name__ == "__main__":
    main()
