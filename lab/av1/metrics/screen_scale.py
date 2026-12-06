#!/usr/bin/env python3
"""The view at a series' noise-rule Q: its bytes, and its error against the series' noise at full size and as the
painter shows it on a screen, in-window (the rule's measure) and over all samples (the preview comparison's).
docs/av1/noise-point.md §The rule judged at the screen's scale

usage: screen_scale.py BUILD SETDIR OUT_DIR [--q Q ...] [--g 8] [--mutate]
       BUILD from ingest/tools.sh; SETDIR from lab/av1/fetch_data.sh; the rule's Q, and each --q beside it
       --mutate compares frame i with source frame i + 1: e_N ÷ σ must leave the noise rule's bar
"""
import argparse
import json
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "profiles"))
sys.path.insert(0, str(ROOT / "ingest/coded-frames"))
import noise_point  # noqa: E402
from ingest import AOM, CUT_DEPTH, cut, depth_cut, ivf_units, lossy_args, write_y4m  # noqa: E402
from quality import noise_band, psnr, sigma, ssim  # noqa: E402
from size import Set  # noqa: E402
from voi import display_windows, window_codes  # noqa: E402

SCREENS = {"phone": (1080, 2100), "desktop": (1920, 1080)}  # docs/client/evidence/preview-vs-preview.md §2, assumed
LIMIT = noise_point.LIMIT


def placed(a, w, h):
    """The painter's placement: bilinear at each destination pixel's centre, edges clamped, no mipmaps."""
    sy, sx = a.shape[0] / h, a.shape[1] / w
    y = np.clip((np.arange(h) + 0.5) * sy - 0.5, 0, a.shape[0] - 1)
    x = np.clip((np.arange(w) + 0.5) * sx - 0.5, 0, a.shape[1] - 1)
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    y1, x1 = np.minimum(y0 + 1, a.shape[0] - 1), np.minimum(x0 + 1, a.shape[1] - 1)
    fy, fx = (y - y0)[:, None], (x - x0)[None, :]
    a = a.astype(np.float64)
    top = a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx
    return top * (1 - fy) + (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy


def ratios(view, whole, inside):
    """e_N ÷ σ in-window (the rule's) and over all samples (preview-vs-preview's), and PSNR at the stored depth."""
    d = view - whole
    x = np.rint(whole).astype(np.int64)
    return dict(en_in=noise_band(d, inside) / sigma(x, inside), en_all=noise_band(d) / sigma(x))


class Series:
    def __init__(self, setdir):
        self.s = Set(Path(setdir))
        meta = display_windows(ROOT / "lab/av1/data.json", self.s.name, Path(setdir).parent)
        self.peak = (1 << self.s.stored) - 1
        self.table = window_codes(meta["windows"][0], meta["rescale"], self.peak)
        self.shift = self.s.stored - CUT_DEPTH if cut(self.s) else 0

    def frame(self, i):
        return self.s.frame(i)[..., 0].astype(np.int32)

    def inside(self, whole):
        c = self.table[np.clip(np.rint(whole).astype(np.int64), 0, self.peak)]
        return (c > 0) & (c < 255)


def frame_sigma(job):
    setdir, i = job
    v = Series(setdir)
    f = v.frame(i)
    return sigma(f, v.inside(f))


def group(job):
    """One group encoded at the view's settings and decoded whole; per frame its bytes and the measures."""
    build, setdir, q, g, k, n, mutate = job
    v = Series(setdir)
    s = v.s
    depth = CUT_DEPTH if v.shift else s.av1_bits
    coded = [depth_cut(v.frame(i), s.stored) if v.shift else v.frame(i) + s.offset for i in range(k, k + n)]
    with tempfile.TemporaryDirectory() as tmp:
        y4m, ivf, yuv = Path(tmp, "in.y4m"), Path(tmp, "out.ivf"), Path(tmp, "out.yuv")
        write_y4m(y4m, [c[..., None] for c in coded], depth, "400")
        subprocess.run([build / f"aom-{AOM}/bin/aomenc", "-q", "-o", ivf, f"--limit={n}", *lossy_args(q, g, depth), y4m],
                       check=True, capture_output=True)
        units = [len(u) for u in ivf_units(ivf)]
        subprocess.run([build / "dav1d/bin/dav1d", "-q", "--threads=1", "-i", ivf, "-o", yuv, "--muxer", "yuv"], check=True,
                       capture_output=True, env={"LD_LIBRARY_PATH": str(build / "dav1d/lib")})
        out = np.fromfile(yuv, "<u2" if depth > 8 else "u1").astype(np.float64)
    per = s.h * s.w * 3 // 2 if out.size == n * s.h * s.w * 3 // 2 else s.h * s.w
    rows = []
    for j in range(n):
        y = out[j * per:j * per + s.h * s.w].reshape(s.h, s.w)
        back = np.clip(y * (1 << v.shift) - (0 if v.shift else s.offset), 0, v.peak)  # client/decode/depth-cut.js
        whole = v.frame(min(k + j + mutate, s.n - 1)).astype(np.float64)
        inside = v.inside(whole)
        d = back - whole
        row = dict(frame=k + j, q=q, g=g, bytes=units[j], psnr=psnr(float(np.mean(d * d)), v.peak),
                   psnr_in=psnr(float(np.mean(d[inside] ** 2)), v.peak), ssim=ssim(np.rint(whole), np.rint(back), v.peak, (1.0,))[0],
                   full=ratios(back, whole, inside))
        for screen, (cw, ch) in SCREENS.items():
            shrink = max(s.w / cw, s.h / ch)
            w, h = round(s.w / shrink), round(s.h / shrink)
            pw = placed(whole, w, h)
            row[screen] = dict(shrink=round(shrink, 3), **ratios(placed(back, w, h), pw, v.inside(pw)))
        rows.append(row)
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("build", type=Path)
    p.add_argument("set")
    p.add_argument("out", type=Path)
    p.add_argument("--q", type=int, nargs="*", default=[])
    p.add_argument("--g", type=int, default=8)
    p.add_argument("--mutate", action="store_true")
    a = p.parse_args()
    noise_point.SRC = a.build / f"aom-{AOM}-src"
    noise_point.AC, noise_point.QINDEX = noise_point.libaom_ac(), noise_point.qindex()
    s = Series(a.set).s
    a.out.mkdir(parents=True, exist_ok=True)
    with Pool() as pool:
        sig = pool.map(frame_sigma, [(a.set, i) for i in range(s.n)])
        stream = min(sig) / (1 << Series(a.set).shift)
        rule = dict(set=s.name, stored=s.stored, cut=bool(Series(a.set).shift), sigma_min=min(sig), sigma_frame=int(np.argmin(sig)),
                    sigma_min_stream=stream, g=a.g, x_star=noise_point.X_STAR[1 if a.g == 1 else 16],
                    q_ladder=noise_point.rule(stream, a.g, 10 if Series(a.set).shift else s.av1_bits),
                    q_integer=noise_point.rule(stream, a.g, 10 if Series(a.set).shift else s.av1_bits, ladder=False))
        print(json.dumps(rule), flush=True)
        summary = [rule]
        for q in sorted({*a.q, rule["q_integer"]}):
            jobs = [(a.build, a.set, q, a.g, k, min(a.g, s.n - k), int(a.mutate)) for k in range(0, s.n, a.g)]
            rows = [r for rs in pool.map(group, jobs) for r in rs]
            tag = f"{s.name}-q{q}-g{a.g}" + ("-mutate" if a.mutate else "")
            with open(a.out / f"{tag}.jsonl", "w") as fh:
                fh.writelines(json.dumps(r) + "\n" for r in rows)
            med = lambda f: round(float(np.median([f(r) for r in rows])), 4)  # noqa: E731
            worst = lambda f: round(float(np.max([f(r) for r in rows])), 4)  # noqa: E731
            cell = dict(set=s.name, q=q, g=a.g, mutate=a.mutate, frames=len(rows), bytes=sum(r["bytes"] for r in rows),
                        psnr=med(lambda r: r["psnr"]), psnr_in=med(lambda r: r["psnr_in"]), ssim=med(lambda r: r["ssim"]))
            for where in ("full", *SCREENS):
                for k in ("en_in", "en_all"):
                    cell[f"{where}_{k}"] = med(lambda r: r[where][k])
                    cell[f"{where}_{k}_worst"] = worst(lambda r: r[where][k])
            cell["passes_in_full"] = cell["full_en_in_worst"] <= LIMIT
            print(json.dumps(cell), flush=True)
            summary.append(cell)
    (a.out / f"{s.name}-summary{'-mutate' if a.mutate else ''}.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
