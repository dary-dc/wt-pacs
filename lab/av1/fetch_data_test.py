#!/usr/bin/env python3
"""A set's metadata.json carries the frame rate its source states, under the from-DICOM route's names: a DICOM
object's FrameTime as frameTimeMs and CineRate as cineRate, a video member's container rate as cineRate; a source
that states none, a DBT object or a still, carries neither. Offline: the pinned files are planted where the fetch
keeps them.

usage: fetch_data_test.py   — needs pydicom, numpy and FFmpeg; exits 1 naming each wrong case
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from pydicom.dataset import Dataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, generate_uid

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_data  # noqa: E402

H, W, N = 16, 16, 3


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def pin(frames) -> str:
    return sha("".join(sha(np.ascontiguousarray(f).tobytes()) for f in frames).encode())


def dicom(out: Path, key: str, rate: dict) -> dict:
    """A US multi-frame object, explicit little-endian, with `rate`'s attributes; its file entry and frames' pin."""
    frames = np.arange(N * H * W, dtype=np.uint8).reshape(N, H, W)
    ds = Dataset()
    ds.file_meta = FileMetaDataset()
    ds.file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
    ds.file_meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.3.1"
    ds.file_meta.MediaStorageSOPInstanceUID = ds.SOPInstanceUID = generate_uid()
    ds.SOPClassUID, ds.Modality = ds.file_meta.MediaStorageSOPClassUID, "US"
    ds.Rows, ds.Columns, ds.SamplesPerPixel, ds.PhotometricInterpretation = H, W, 1, "MONOCHROME2"
    ds.BitsAllocated, ds.BitsStored, ds.HighBit, ds.PixelRepresentation, ds.NumberOfFrames = 8, 8, 7, 0, N
    for k, v in rate.items():
        setattr(ds, k, v)
    ds.PixelData = frames.tobytes()
    path = out / "dicom" / key
    path.parent.mkdir(parents=True, exist_ok=True)
    ds.save_as(path, enforce_file_format=True)
    return {"files": [{"key": key, "sha256": sha(path.read_bytes())}], "frames_sha256": pin(frames)}


def member(tmp: Path, name: str, args: list) -> bytes:
    subprocess.run(["ffmpeg", "-v", "error", *args, str(tmp / name)], check=True)
    return (tmp / name).read_bytes()


def archive(out: Path, tmp: Path, url: str, name: str, data: bytes, decode: str) -> dict:
    path = out / "archives" / url.rsplit("/", 1)[1]
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(name, data)
    frames = fetch_data.ffmpeg_frames(data, decode)[0]
    return {"archive": {"url": url, "sha256": sha(path.read_bytes())}, "members": [{"name": name, "sha256": sha(data)}],
            "decode": decode, "frames_sha256": pin(frames)}


def main() -> None:
    fails = []
    with tempfile.TemporaryDirectory() as t:
        tmp, out = Path(t), Path(t) / "out"
        lavfi = ["-f", "lavfi", "-i", f"testsrc=size={W}x{H}:rate=30:duration=0.1"]
        cases = [
            ("a cine object's FrameTime and CineRate", "lossy-sourced",
             dicom(out, "cine.dcm", {"FrameTime": "30.38784", "CineRate": "32"}), {"frameTimeMs": 30.38784, "cineRate": 32.0}),
            ("an object that states no rate", "sound", dicom(out, "stack.dcm", {}), {}),
            ("a video member's container rate", "lossy-sourced",
             archive(out, tmp, "https://example.org/a.zip", "clip.avi", member(tmp, "clip.avi", [*lavfi, "-c:v", "mpeg4"]), "luma"),
             {"cineRate": 30.0}),
            ("a still", "unknown",
             archive(out, tmp, "https://example.org/b.zip", "still.png", member(tmp, "still.png", [*lavfi, "-frames:v", "1", "-pix_fmt", "gray"]), "png"),
             {}),
        ]
        for i, (what, provenance, spec, want) in enumerate(cases):
            spec.update(name=f"set{i}", provenance=provenance, collection="c", series="s", licence="l", doi="d")
            fetch_data.extract(spec, str(out))
            meta = json.loads((out / spec["name"] / "metadata.json").read_text())
            got = {k: meta[k] for k in ("frameTimeMs", "cineRate") if k in meta}
            if got != want:
                fails.append(f"{what}: {got}, expected {want}")
    for f in fails:
        print("FAIL:", f)
    print(f"{len(cases) - len(fails)}/{len(cases)} cases right")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
