# A synthetic 10-bit grey volume as lab/av1/fetch_data.py writes a set: NNN.raw, NNN.sha256, metadata.json.
import hashlib, json, sys
import numpy as np
out, n, h, w = sys.argv[1], 24, 3328, 2560
rng = np.random.default_rng(7)
y, x = np.mgrid[0:h, 0:w]
lo, hi = 1023, 0
for i in range(n):
    f = 300 + 200 * np.sin(x / 23 + i / 5) * np.cos(y / 31) + 250 * np.exp(-((x - 1280 - 30 * i) ** 2 + (y - 1664) ** 2) / 200000)
    f = np.clip(f + rng.normal(0, 12, f.shape), 0, 1023).astype("<u2")
    lo, hi = min(lo, int(f.min())), max(hi, int(f.max()))
    b = f.tobytes()
    open(f"{out}/{i:03d}.raw", "wb").write(b)
    open(f"{out}/{i:03d}.sha256", "w").write(hashlib.sha256(b).hexdigest())
json.dump(dict(frameCount=n, width=w, height=h, channels=1, bitsStored=10, signed=False, min=lo, max=hi, photometric="MONOCHROME2"),
          open(f"{out}/metadata.json", "w"), indent=1)
