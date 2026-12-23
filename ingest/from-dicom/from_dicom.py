#!/usr/bin/env python3
"""One DICOM series to a served HTJ2K bundle: OUT.sbnd and OUT.metadata.json, nothing at all unless every frame
decodes back to its source — docs/FIXTURES.md §From DICOM.

usage: from_dicom.py BUILD INPUT OUT.sbnd [--jobs N]
  INPUT one multi-frame object, or a folder of single-frame objects of one series
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "coded-frames"))
import dicom_series  # noqa: E402
import ingest  # noqa: E402

PACK = Path(os.environ.get("CARGO_TARGET_DIR", ingest.ROOT / "target")) / "release/pack-series"
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build", type=Path)
    ap.add_argument("input", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    if not PACK.exists():
        sys.exit(f"no {PACK}: cargo build --release -p pack-series")
    try:
        s, ds = dicom_series.series(a.input)
        meta = dicom_series.display(ds)
        coded = ingest.coded(a.build, s, s.n, "htj2k", a.jobs)
    except (dicom_series.Refused, ingest.Refused) as e:
        sys.exit(f"{a.input.name}: nothing written — {e}")
    text = json.dumps(ingest.metadata(s, meta), indent=1) + "\n"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i, data in coded:
            (tmp / f"{i:03d}.htj2k").write_bytes(data)
        (tmp / "metadata.json").write_text(text)
        pack = subprocess.run([PACK, "--metadata", tmp / "metadata.json", "--frames", tmp, "--output", a.out],
                              capture_output=True, text=True)
    if pack.returncode:
        sys.exit(f"{a.input.name}: nothing written — {pack.stderr.strip()}")
    a.out.with_suffix(".metadata.json").write_text(text)
    print(f"{a.input.name}: {s.n} frames, {sum(len(d) for _, d in coded)} B htj2k, every one exact → {a.out}")


if __name__ == "__main__":
    main()
