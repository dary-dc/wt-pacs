#!/usr/bin/env python3
"""The coded rows of docs/queue QG-MODALITY-SURVEY §5: each (set, Q, G, layout) coded by the product's ingest, every
frame decoded back by native dav1d and measured against its source. README.md says what each field means.

usage: coded.py BUILD INGEST WORK OUT.jsonl SETDIR ... --cells 8:1,10:1 [--layouts 400,420] [--jobs 4]
"""
import argparse
import json
import struct
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "metrics"))
sys.path.insert(0, str(HERE.parent / "profiles"))
sys.path.insert(0, str(HERE.parent))
import noise_point  # noqa: E402
import quality  # noqa: E402
from noise import blocks_inside, diagonal  # noqa: E402
from size import Set  # noqa: E402
from voi import display_windows, window_codes  # noqa: E402

PAYLOAD_HEAD = 16 + 4  # the header, then one unit's length: docs/av1/payload-format.md §Payload, n = 1


def display(meta, peak):
    return [window_codes(w, meta["rescale"], peak) for w in meta["windows"]] or [np.arange(peak + 1).clip(0, 255)]


def run(cmd):
    t0 = time.perf_counter()
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{cmd[1] if len(cmd) > 1 else cmd[0]}: {r.stderr.strip() or r.stdout.strip()}")
    return time.perf_counter() - t0


def ingest(a, path, out, *extra):
    return run([sys.executable, a.ingest / "lab/av1/tools/ingest_coded.py", a.build, path, out, "--jobs", a.jobs, *extra])


def units(out, n):
    return [(out / f"{i:03d}.av1").read_bytes()[PAYLOAD_HEAD:] for i in range(n)]


def ivf(path, us, w, h, rate=25):
    head = struct.pack("<4sHH4sHHIIII", b"DKIF", 0, 32, b"AV01", w, h, rate, 1, len(us), 0)
    path.write_bytes(head + b"".join(struct.pack("<IQ", len(u), i) + u for i, u in enumerate(us)))


def luma(path, s, depth):
    raw = np.memmap(path, "u1", "r")
    pos = bytes(raw[:256]).index(b"\n") + 1
    mono = b"Cmono" in bytes(raw[:pos])
    dt = np.dtype("u1" if depth == 8 else "<u2")
    size = (s.h * s.w + (0 if mono else 2 * ((s.h + 1) // 2) * ((s.w + 1) // 2))) * dt.itemsize
    for _ in range(s.n):
        pos += 6
        yield np.frombuffer(raw, dt, s.h * s.w, pos).reshape(s.h, s.w).astype(np.int32)
        pos += size


def tissue_ssim(v, x, peak, tissue):
    lum, cs = quality.ssim_terms(v.astype(np.float64), x.astype(np.float64), peak)
    m = tissue[5:-5, 5:-5]
    return float(np.mean((lum * cs)[m])) if m.any() else None


def series_row(s, tables):
    """σ per frame as the noise rule reads it, and the finest diagonal band's correlation between neighbours."""
    sig, rho, prev = [], [], None
    for i in range(s.n):
        v = s.frame(i)[..., 0].astype(np.int32) + s.offset
        inside = (tables[0][v - s.offset] > 0) & (tables[0][v - s.offset] < 255)
        sig.append(quality.sigma(v, inside))
        d, m = diagonal(v), blocks_inside(inside)
        if prev is not None:
            keep = m & prev[1]
            a, b = d[keep], prev[0][keep]
            rho.append(float(np.corrcoef(a, b)[0, 1]) if a.size > 1 else None)
        prev = (d, m)
    return dict(kind="series", set=s.name, frames=s.n, width=s.w, height=s.h, bits_stored=s.stored, sigma=sig,
                rho_finest=rho)


def measure(s, decoded, tables, shift):
    peak = (1 << s.stored) - 1
    out = []
    for i, p in enumerate(decoded):
        v = s.frame(i)[..., 0].astype(np.int32) + s.offset
        x = p << shift
        d = (x - v).astype(np.float64)
        inside = (tables[0][v - s.offset] > 0) & (tables[0][v - s.offset] < 255)
        tissue = v - s.offset != 0
        xs = np.clip(x - s.offset, 0, peak)
        moves = quality.display_moves(tables[0][v - s.offset], tables[0][xs])
        out.append(dict(mse=float(np.mean(d * d)), mse_tissue=float(np.mean(d[tissue] ** 2)) if tissue.any() else None,
                        ssim=quality.ssim(v, x, peak, weights=(1.0,))[0], ssim_tissue=tissue_ssim(v, x, peak, tissue),
                        err_noise_band=quality.noise_band(d, inside), max_abs=int(np.abs(d).max()),
                        display_max=moves["max"], display_ge1=moves["ge1"] / max(moves["n"], 1)))
    return out


def cell(a, s, path, q, g, layout, tables):
    out = a.work / f"{s.name}-q{q}-g{g}-{layout}"
    wall = ingest(a, path, out, "--lossy", q, g, "--exact-series", s.name, "--grey8", layout)
    meta = json.loads((out / "metadata.json").read_text())
    depth = meta["lossy"]["depth"]
    us = units(out, s.n)
    ivf(out / "all.ivf", us, s.w, s.h)
    run([a.build / "dav1d/bin/dav1d", "-q", "--threads=1", "-i", out / "all.ivf", "-o", out / "dec.y4m"])
    shift = s.stored - depth if "bitsStored" in meta["lossy"] else 0
    frames = measure(s, luma(out / "dec.y4m", s, depth), tables, shift)
    (out / "dec.y4m").unlink()
    return dict(kind="cell", set=s.name, q=q, g=g, layout=layout, depth=depth, cut=shift, units=[len(u) for u in us],
                ingest_wall=wall, delta=noise_point.delta(q, depth) * (1 << shift), frames=frames)


def exact_row(a, s, path):
    out = a.work / f"{s.name}-htj2k"
    ingest(a, path, out, "--codec", "htj2k")
    return dict(kind="exact", set=s.name, bytes=sum((out / f"{i:03d}.htj2k").stat().st_size for i in range(s.n)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build", type=Path)
    ap.add_argument("ingest", type=Path, help="the checkout whose ingest codes the cells")
    ap.add_argument("work", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("sets", nargs="+", type=Path)
    ap.add_argument("--cells", type=lambda v: [tuple(int(x) for x in c.split(":")) for c in v.split(",")], required=True)
    ap.add_argument("--layouts", default="400")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    a.build, a.work = a.build.resolve(), a.work.resolve()
    a.work.mkdir(parents=True, exist_ok=True)
    noise_point.AC, noise_point.QINDEX = noise_point.libaom_ac(), noise_point.qindex()
    rows = [json.loads(r) for r in a.out.open()] if a.out.exists() else []
    have = {(r["kind"], r["set"], r.get("q"), r.get("g"), r.get("layout")) for r in rows}
    with open(a.out, "a") as fh:
        def put(row):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
        for path in a.sets:
            s = Set(path.resolve())
            meta = display_windows(HERE.parent / "data.json", s.name, path.resolve().parent)
            tables = display(meta, (1 << s.stored) - 1)
            if ("series", s.name, None, None, None) not in have:
                put(series_row(s, tables))
            if ("exact", s.name, None, None, None) not in have:
                put(exact_row(a, s, path.resolve()))
            layouts = a.layouts.split(",") if s.stored == 8 else ["400"]
            for q, g in a.cells:
                for layout in layouts:
                    if ("cell", s.name, q, g, layout) in have:
                        continue
                    r = cell(a, s, path.resolve(), q, g, layout, tables)
                    put(r)
                    e = [f["err_noise_band"] for f in r["frames"]]
                    print(s.name, f"Q{q} G{g} {layout}", sum(r["units"]), "B", f"ingest {r['ingest_wall']:.0f} s",
                          f"max e_N {max(e):.3f}", flush=True)


if __name__ == "__main__":
    main()
