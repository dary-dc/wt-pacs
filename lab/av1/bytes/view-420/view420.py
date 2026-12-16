#!/usr/bin/env python3
"""A DBT view's bytes and quality coded as 4:0:0 (today's) and as 4:2:0 with neutral chroma (the form a phone's AV1
hardware decodes), at the same settings: docs/decode/hardware.md §20.

usage: view420.py BUILD SETDIR OUTDIR Q G [G ...]     BUILD from ingest/tools.sh; SETDIR from lab/av1/fetch_data.sh
       view420.py --mutate ...                         the 4:2:0 arm's chroma forced off neutral: the check must say so
"""
import json
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parents[4] / "ingest/coded-frames"))
sys.path.insert(0, str(HERE.parents[2] / "metrics"))
from size import Set  # noqa: E402
from ingest import AOM, ivf_units, write_y4m  # noqa: E402
from quality import noise_band, psnr, sigma, ssim  # noqa: E402

MUTATE = "--mutate" in sys.argv
GREY420 = ["--color-primaries=bt709", "--transfer-characteristics=bt709", "--matrix-coefficients=bt709"]  # ingest.py's, on claude/us-element


def args(q, g, depth, layout):
    """ingest.lossy_args at this branch, the layout's flag in place of --monochrome: the view's settings either way."""
    group = ["--kf-max-dist=0"] if g == 1 else [f"--kf-min-dist={g}", f"--kf-max-dist={g}"]
    return ["--ivf", "--disable-warning-prompt", "--good", "--cpu-used=6", "--threads=1", "--passes=1", "--tune=psnr", "--end-usage=q",
            f"--cq-level={q}", f"--min-q={q}", f"--max-q={q}", "--deltaq-mode=0", "--aq-mode=0",
            "--denoise-noise-level=0", "--lag-in-frames=0", "--auto-alt-ref=0", *group,
            *(["--monochrome"] if layout == "400" else GREY420), "--profile=0", f"--bit-depth={depth}", f"--input-bit-depth={depth}"]


def off_neutral(y4m, h, w, n):
    """Every frame's V plane set to 600: the encoder then has chroma to keep, and the check must count it."""
    raw = bytearray(y4m.read_bytes())
    start, c = raw.index(b"\n") + 1, 2 * ((h + 1) // 2) * ((w + 1) // 2)
    for j in range(n):
        v = start + j * (6 + 2 * h * w + 2 * c) + 6 + 2 * h * w + c
        raw[v:v + c] = np.full(c // 2, 600, "<u2").tobytes()
    y4m.write_bytes(raw)


def group(job):
    """One group encoded and decoded whole: its units' bytes, and per frame the luma and the chroma back."""
    build, setdir, q, g, k, n, layout = job
    s = Set(Path(setdir))
    frames = [s.frame(i)[..., 0].astype(np.int32) + s.offset for i in range(k, k + n)]
    with tempfile.TemporaryDirectory() as tmp:
        y4m, ivf, yuv = Path(tmp, "in.y4m"), Path(tmp, "out.ivf"), Path(tmp, "out.yuv")
        write_y4m(y4m, [f[..., None] for f in frames], 10, layout)
        if MUTATE and layout == "420":
            off_neutral(y4m, s.h, s.w, n)
        subprocess.run([build / f"aom-{AOM}/bin/aomenc", "-q", "-o", ivf, f"--limit={n}", *args(q, g, 10, layout), y4m],
                       check=True, capture_output=True)
        units = [len(u) for u in ivf_units(ivf)]
        subprocess.run([build / "dav1d/bin/dav1d", "-q", "-i", ivf, "-o", yuv, "--muxer", "yuv"], check=True, capture_output=True)
        out = np.fromfile(yuv, "<u2")
    h, w = s.h, s.w
    cy, cx = (h + 1) // 2, (w + 1) // 2
    per = h * w + (2 * cy * cx if layout == "420" else 0)
    if out.size != per * n or len(units) != n:
        raise SystemExit(f"G {g} frame {k} {layout}: {len(units)} units, {out.size} samples for {n} frames")
    rows = []
    for j in range(n):
        f = out[j * per:(j + 1) * per]
        y = f[:h * w].reshape(h, w).astype(np.int32)
        src = frames[j]
        mse = float(np.mean((y - src) ** 2.0))
        one, _ = ssim(src, y, 1023, (1.0,))
        row = dict(frame=k + j, layout=layout, q=q, g=g, bytes=units[j], psnr=psnr(mse, 1023), ssim=one,
                   en_over_sigma=noise_band(y - src) / sigma(src))
        if layout == "420":
            c = f[h * w:].astype(np.int32) - 512
            row.update(chroma_off=int(np.count_nonzero(c)), chroma_max=int(np.abs(c).max()))
        rows.append((row, y))
    return rows


def main():
    av = [a for a in sys.argv[1:] if a != "--mutate"]
    build, setdir, outdir, q, gs = Path(av[0]), Path(av[1]), Path(av[2]), int(av[3]), [int(g) for g in av[4:]]
    s = Set(setdir)
    jobs = [(build, str(setdir), q, g, k, min(g, s.n - k), layout) for g in gs for k in range(0, s.n, g) for layout in ("400", "420")]
    outdir.mkdir(parents=True, exist_ok=True)
    with Pool() as pool, open(outdir / "rows.jsonl", "w") as fh:
        lumas = {}
        for rows in pool.imap(group, jobs):
            for row, y in rows:
                fh.write(json.dumps(row) + "\n")
                lumas.setdefault((row["g"], row["frame"]), []).append((row, y))
    summary = []
    for g in gs:
        pairs = [v for (gg, _), v in sorted(lumas.items()) if gg == g]
        b = {lay: sum(r["bytes"] for v in pairs for r, _ in v if r["layout"] == lay) for lay in ("400", "420")}
        med = lambda lay, key: float(np.median([r[key] for v in pairs for r, _ in v if r["layout"] == lay]))
        same = sum(1 for v in pairs if np.array_equal(v[0][1], v[1][1]))
        diff = max(int(np.abs(v[0][1] - v[1][1]).max()) for v in pairs)
        off = [r for v in pairs for r, _ in v if r["layout"] == "420" and r["chroma_off"]]
        summary.append(dict(g=g, q=q, frames=len(pairs), bytes_400=b["400"], bytes_420=b["420"], ratio=b["420"] / b["400"],
                            psnr_400=med("400", "psnr"), psnr_420=med("420", "psnr"), ssim_400=med("400", "ssim"),
                            ssim_420=med("420", "ssim"), en_400=med("400", "en_over_sigma"), en_420=med("420", "en_over_sigma"),
                            luma_identical_frames=same, luma_max_diff=diff, frames_chroma_not_neutral=len(off),
                            chroma_max=max((r["chroma_max"] for r in off), default=0)))
    (outdir / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
