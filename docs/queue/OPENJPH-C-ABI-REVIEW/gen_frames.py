"""gen_frames.py <ojph_compress> <dir>: the 48 generated codestreams of diffdecode.txt (OpenJPH 0.33.0 built natively, seed 20261222).
Grey 8/12/16-bit at 1x1 to 1000x777, 0/2/5 decompositions; RGB 8/16-bit with and without the colour transform; signed 12/16-bit."""
import numpy as np, subprocess, itertools, sys, os
C, out = sys.argv[1], sys.argv[2]
os.chdir(out)
rng = np.random.default_rng(20261222)
def img(w, h, top, comps=1):
    y, x = np.mgrid[0:h, 0:w]
    a = np.where(rng.random((h, w)) < 0.3, rng.integers(0, top + 1, (h, w)), (x * 37 + y * 11) % (top + 1)).astype(np.int64)
    return np.stack([np.roll(a, k * 3, axis=1) for k in range(comps)], -1) if comps > 1 else a
def pnm(path, a, top):
    comps = 1 if a.ndim == 2 else a.shape[2]; h, w = a.shape[:2]
    with open(path, "wb") as f:
        f.write(f"{'P5' if comps == 1 else 'P6'}\n{w} {h}\n{top}\n".encode()); f.write(a.astype(">u2" if top > 255 else "u1").tobytes())
def enc(src, name, extra):
    subprocess.run([C, "-i", src, "-o", f"{name}.j2c", "-reversible", "true"] + extra, check=True, capture_output=True)
for (w, h), bits in itertools.product([(1, 1), (7, 5), (64, 64), (513, 257), (1000, 777)], [8, 12, 16]):
    top = (1 << bits) - 1; pnm(f"g{w}x{h}-{bits}.pgm", img(w, h, top), top)
    for d in [0, 2, 5]:
        if not d or min(w, h) >= (1 << d):
            enc(f"g{w}x{h}-{bits}.pgm", f"grey{bits}-{w}x{h}-d{d}", ["-num_decomps", str(d)] + (["-bit_depth", "12"] if bits == 12 else []))
for (w, h), bits in itertools.product([(7, 5), (513, 257)], [8, 16]):
    top = (1 << bits) - 1; pnm(f"c{w}x{h}-{bits}.ppm", img(w, h, top, 3), top)
    for ct in ["true", "false"]:
        enc(f"c{w}x{h}-{bits}.ppm", f"rgb{bits}-{w}x{h}-ct{ct}", ["-colour_trans", ct, "-num_decomps", "3" if w > 8 else "0"])
for (w, h), bits in itertools.product([(64, 64), (513, 257)], [12, 16]):
    lo, hi = -(1 << (bits - 1)), (1 << (bits - 1)) - 1
    a = rng.integers(lo, hi + 1, (h, w)).astype("<i2"); a[: h // 2] = np.clip(a[: h // 2] // 64, lo, hi); a.tofile(f"s{w}x{h}-{bits}.raw")
    enc(f"s{w}x{h}-{bits}.raw", f"signed{bits}-{w}x{h}", ["-dims", f"{{{w},{h}}}", "-num_comps", "1", "-signed", "true",
        "-bit_depth", str(bits), "-downsamp", "{1,1}", "-num_decomps", "3"])
