"""A noise proxy per DBT volume, in the view's 10-bit units: Immerkær's estimator (the mean |3×3 Laplacian| ×
√(π/2) ÷ 6) over the middle frame's tissue (samples above the frame's 10th percentile, a crude mask of the air), its
neighbour correlation at offset 0, and Δ(8) ÷ σ. A proxy, not the quality study's σ.

usage: python3 -I noise.py DATA SET...
"""
import json
import sys
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path("/home/user/rel/lab/av1")))
import size  # noqa: E402

DELTA_8 = 122 / 8  # libaom 3.15.1 ac_qlookup_10_QTX[32] ÷ 8, 10-bit sample units


def lap(f):
    return f[:-2, 1:-1] + f[2:, 1:-1] + f[1:-1, :-2] + f[1:-1, 2:] - 4 * f[1:-1, 1:-1]


for name in sys.argv[2:]:
    s = size.Set(Path(sys.argv[1]) / name)
    scale = 2 ** (s.stored - 10) if s.stored > 10 else 1
    k = s.n // 2
    a, b = (s.frame(i).astype(np.float64) / scale for i in (k, k + 1))
    la, lb = lap(a), lap(b)
    mask = a[1:-1, 1:-1] > np.percentile(a, 10)
    sigma = np.abs(la[mask]).mean() * np.sqrt(np.pi / 2) / 6
    rho = np.corrcoef(la[mask], lb[mask])[0, 1]
    print(json.dumps({"set": name, "sigma10": round(sigma, 2), "delta8_over_sigma": round(DELTA_8 / sigma, 2), "rho_lap": round(rho, 3)}))
