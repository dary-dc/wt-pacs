#!/usr/bin/env python3
"""The conformance sets through both ingests, each against a second reader: docs/FIXTURES.md §Conformance sets.

usage: check.py BUILD DATA WORK [SET ...]   — DATA as fetch.sh wrote it; one line a set, rows in WORK/rows.json
"""
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pydicom

ROOT = Path(__file__).resolve().parents[2]
for p in ("ingest/from-dicom", "ingest/from-parser", "ingest/coded-frames", "lab/av1"):
    sys.path.insert(0, str(ROOT / p))
import dicom_series  # noqa: E402
import same  # noqa: E402

QA, ENH = "dcm_qa_philips/In", "dcm_qa_enh/In"
SETS = {
    "Bangalore_2008": f"{QA}/Bangalore_2008/dwi_no-phi",
    "Magdeburg_2014": f"{QA}/Magdeburg_2014/fmri",
    "Rosetta_2013": f"{QA}/Rosetta_2013/1101/dti.dcm",
    "Vanderbilt_2018": f"{QA}/Vanderbilt_2018/601_WIP_dti_ax",
    "enh_t1": f"{ENH}/Philips/IM_0006_T1.dcm",
    "enh_fmap": f"{ENH}/Philips/IM_0027_fMAP.dcm",
    "enh_fmri": f"{ENH}/Philips/IM_0035_fMRI.dcm",
    "enh_dti": f"{ENH}/Canon/DTI_PA.dcm",
    "enh_xa10": f"{ENH}/Siemens/XA10",
}
LONG = {b"OB", b"OD", b"OF", b"OL", b"OV", b"OW", b"SQ", b"SV", b"UC", b"UN", b"UR", b"UT", b"UV"}
ITEM, ITEM_END, SEQ_END = 0xFFFEE000, 0xFFFEE00D, 0xFFFEE0DD
SHARED, PER, VOI, TRANSFORM = 0x52009229, 0x52009230, 0x00289132, 0x00289145
IDENTIFYING = {"PatientName", "PatientID", "OtherPatientIDs", "PatientBirthDate", "AccessionNumber", "StudyID",
               "StudyDate", "SeriesDate", "AcquisitionDate", "ContentDate", "InstitutionName", "InstitutionAddress",
               "ReferringPhysicianName", "PerformingPhysicianName", "OperatorsName", "StationName", "DeviceSerialNumber"}


def tag_at(b, i):
    g, e = struct.unpack_from("<HH", b, i)
    return g << 16 | e


def elements(b, i, end):
    """Explicit VR little-endian elements from i to end or to an item's end: {tag: bytes, or a list of items}."""
    out = {}
    while i < end:
        tag = tag_at(b, i)
        if tag == ITEM_END:
            return out, i + 8
        vr = b[i + 4:i + 6]
        n, i = (struct.unpack_from("<I", b, i + 8)[0], i + 12) if vr in LONG else (struct.unpack_from("<H", b, i + 6)[0], i + 8)
        if vr == b"SQ":
            out[tag], i = sequence(b, i, n)
        elif n == 0xFFFFFFFF:
            raise ValueError(f"({tag >> 16:04X},{tag & 0xFFFF:04X}) {vr.decode()} of undefined length")
        else:
            out[tag], i = b[i:i + n], i + n
    return out, i


def sequence(b, i, n):
    stop = len(b) if n == 0xFFFFFFFF else i + n
    items = []
    while i < stop:
        tag, length = tag_at(b, i), struct.unpack_from("<I", b, i + 4)[0]
        i += 8
        if tag == SEQ_END:
            break
        assert tag == ITEM, f"item expected at {i - 8}"
        item, i = elements(b, i, len(b) if length == 0xFFFFFFFF else i + length)
        items.append(item)
    return items, i


def read(path):
    """The second reader: the file's own bytes, not pydicom's."""
    b = path.read_bytes()
    assert b[128:132] == b"DICM"
    meta_len = struct.unpack_from("<I", b, 140)[0]
    meta, _ = elements(b, 132, 144 + meta_len)
    assert meta[0x00020010].rstrip(b"\0 ") == b"1.2.840.10008.1.2.1", "explicit VR little endian only"
    return elements(b, 144 + meta_len, len(b))[0]


def numbers(v):
    return [float(x) for x in v.decode().strip("\0 ").split("\\")]


def frame_display(top, per, shared):
    def pick(seq):
        for g in (per, shared):
            if g and seq in g:
                return g[seq][0]
        return top

    t, w = pick(TRANSFORM), pick(VOI)
    out = {"rescale": {"slope": numbers(t[0x00281053])[0] if 0x00281053 in t else 1.0,
                       "intercept": numbers(t[0x00281052])[0] if 0x00281052 in t else 0.0}}
    if 0x00281050 in w:
        function = w[0x00281056].decode().strip("\0 ") if 0x00281056 in w else "LINEAR"
        out["window"] = {"center": numbers(w[0x00281050]), "width": numbers(w[0x00281051]), "function": function}
    return out


def second_reader(src):
    """Each frame's display attributes and stored samples, the files ordered by their own InstanceNumber."""
    tops = [read(f) for f in ([src] if src.is_file() else sorted(src.iterdir()))]
    tops.sort(key=lambda t: int(numbers(t[0x00200013])[0]))
    frames, samples = [], []
    for top in tops:
        n = int(numbers(top[0x00280008])[0]) if 0x00280008 in top else 1
        shared = top.get(SHARED, [None])[0]
        per = top.get(PER) or [None] * n
        frames += [frame_display(top, per[i], shared) for i in range(n)]
        rows, cols, stored, high, signed = (struct.unpack("<H", top[t])[0] for t in (
            0x00280010, 0x00280011, 0x00280101, 0x00280102, 0x00280103))
        v = np.frombuffer(top[0x7FE00010], "<u2", count=n * rows * cols).astype(np.int32)
        v = (v >> (high + 1 - stored)) & ((1 << stored) - 1)
        v = np.where(v >> (stored - 1) == 1, v - (1 << stored), v) if signed else v
        samples += [digest(f) for f in v.reshape(n, rows, cols)]
    return frames, samples


def ingest_display(meta, n):
    per = meta.get("perFrame", {})
    return [{k: per[k][i] if k in per else meta[k] for k in ("rescale", "window") if k in per or k in meta}
            for i in range(n)]


def nifti(path):
    """Every 2-D slice of a NIfTI-1 file dcm2niix wrote, with its scaling; None when not stored as integers."""
    b = path.read_bytes()
    dim = struct.unpack_from("<8h", b, 40)
    datatype, offset = struct.unpack_from("<h", b, 70)[0], int(struct.unpack_from("<f", b, 108)[0])
    slope, inter = struct.unpack_from("<2f", b, 112)
    dtype = {4: "<i2", 512: "<u2", 2: "u1", 256: "i1"}.get(datatype)
    if dtype is None:
        return None, dim, (slope, inter)
    x, y = dim[1], dim[2]
    a = np.frombuffer(b, dtype, offset=offset, count=int(np.prod([d for d in dim[1:dim[0] + 1]])))
    return a.reshape(-1, y, x), dim, (slope, inter)


def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).astype("<i4").tobytes()).hexdigest()


def dcm2niix(build_dir, src, out, mine):
    """Each volume dcm2niix writes: its shape, its scaling, and how many of its slices are frames of the ingest."""
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    one = ["-s", "y"] if src.is_file() else []
    subprocess.run([build_dir / "dcm2niix", *one, "-b", "y", "-z", "n", "-p", "n", "-f", "%s_%e_%p", "-o", out, src],
                   capture_output=True, check=True)
    volumes = []
    for f in sorted(out.glob("*.nii")):
        a, dim, scale = nifti(f)
        v = {"shape": list(dim[1:dim[0] + 1]), "scale": [round(x, 6) for x in scale]}
        if a is not None:
            flips = (lambda x: x[::-1], lambda x: x, lambda x: x[:, ::-1], lambda x: x[::-1, ::-1])
            v["slicesInIngest"] = f"{sum(any(digest(t(s)) in mine for t in flips) for s in a)}/{len(a)}"
        volumes.append(v)
    return volumes


def order(ds_list):
    """Where each frame lies, in the ingest's order: positions, images a position, and moves between positions."""
    where = []
    for d in ds_list:
        per = d.get("PerFrameFunctionalGroupsSequence")
        if per:
            where += [tuple(round(float(x), 2) for x in g.PlanePositionSequence[0].ImagePositionPatient) for g in per]
        else:
            where += [tuple(round(float(x), 2) for x in d.ImagePositionPatient)] * int(d.get("NumberOfFrames", 1))
    moves = sum(a != b for a, b in zip(where, where[1:]))
    return {"positions": len(set(where)), "imagesAPosition": sorted(Counter(Counter(where).values())), "moves": moves}


def identifiers(ds_list):
    found = set()
    for d in ds_list:
        for e in d.iterall():
            v = str(e.value) if e.VR in ("PN", "DA", "DT", "UI") or e.keyword in IDENTIFYING else ""
            if len(v) >= 4 and not v.startswith("1.2.840.10008."):
                found.add(v)
    return found


def check(build, dcm2niix_dir, name, src, work):
    w = work / name
    w.mkdir(parents=True, exist_ok=True)
    out = w / f"{name}.sbnd"
    r = subprocess.run([sys.executable, ROOT / "ingest/from-dicom/from_dicom.py", build, src, out, "--codec", "htj2k"],
                       capture_output=True, text=True)
    row = {"set": name, "ingest": (r.stdout + r.stderr).strip().replace(str(out), "OUT.sbnd")}
    if r.returncode:
        return row, False
    s, ds_list = dicom_series.series(src)
    meta = json.loads(out.with_suffix(".metadata.json").read_text())
    theirs, their_samples = second_reader(src)
    ours = ingest_display(meta, s.n)
    row["display"] = {"frames": s.n, "differ": sum(a != b for a, b in zip(theirs, ours)) + abs(len(theirs) - len(ours)),
                      "windows": len({json.dumps(f.get("window")) for f in ours}),
                      "rescales": len({json.dumps(f["rescale"]) for f in ours}), "perFrame": sorted(meta.get("perFrame", {}))}
    lab = w / "set"
    lab.mkdir(exist_ok=True)
    mine = []
    for i in range(s.n):
        raw = np.ascontiguousarray(s.frame(i)).tobytes()
        (lab / f"{i:03d}.raw").write_bytes(raw)
        (lab / f"{i:03d}.sha256").write_text(hashlib.sha256(raw).hexdigest() + "\n")
        mine.append(digest(s.frame(i)[:, :, 0]))
    (lab / "metadata.json").write_text(json.dumps({"frameCount": s.n, "width": s.w, "height": s.h, "channels": s.ch,
                                                   "bitsStored": s.stored, "signed": s.signed, "min": s.lo, "max": s.hi,
                                                   "photometric": meta["photometric"]}))
    row["samplesDiffer"] = sum(a != b for a, b in zip(mine, their_samples)) + abs(len(mine) - len(their_samples))
    ok, row["bothIngests"] = same.same(build, lab, w / "same")
    row["dcm2niix"] = dcm2niix(dcm2niix_dir, src, w / "nii", set(mine))
    rescales = {json.dumps([round(f["rescale"]["slope"], 6), round(f["rescale"]["intercept"], 6)]) for f in ours}
    missed = [v for v in row["dcm2niix"] if "slicesInIngest" not in v or v["slicesInIngest"].split("/")[0] == "0"
              or json.dumps(v["scale"]) not in rescales]
    row["order"] = order(ds_list)
    logged = json.dumps({k: v for k, v in row.items() if k != "set"}).encode()  # the set keeps its source's name
    seen = out.read_bytes() + out.with_suffix(".metadata.json").read_bytes() + logged
    row["identifiersCarried"] = sum(v.encode() in seen for v in identifiers(ds_list))
    bad = not ok or row["display"]["differ"] or row["samplesDiffer"] or row["identifiersCarried"] or missed
    return row, bool(bad)


def main():
    build, data, work = map(Path, sys.argv[1:4])
    names = sys.argv[4:] or list(SETS)
    rows, failed = [], []
    for name in names:
        row, bad = check(build, data / "dcm2niix-src/b/bin", name, data / SETS[name], work)
        rows.append(row)
        failed += [name] if bad else []
        print(json.dumps(row), flush=True)
    (work / "rows.json").write_text(json.dumps(rows, indent=1) + "\n")
    sys.exit(f"FAILED: {' '.join(failed)}" if failed else 0)


if __name__ == "__main__":
    main()
