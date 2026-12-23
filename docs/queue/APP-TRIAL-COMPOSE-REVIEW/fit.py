# The iOS screenshot against the kept paint under candidate geometries: mean |Δ| over a 900 × 900 interior box.
#   python3 -I fit.py SCREEN.png SCROLL.rgba
import sys
import numpy as np
from PIL import Image
s = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
p = Image.frombuffer("RGBA", (960, 960), open(sys.argv[2], "rb").read()).convert("RGB")
fx, fy = 1179 / 1170, 2556 / 2532
def score(x0, y0, w, h):
    im = np.asarray(p.resize((round(w), round(h)), Image.BILINEAR)).astype(float)
    return np.abs(s[round(y0):round(y0) + 900, round(x0):round(x0) + 900] - im[:900, :900]).mean()
for name, g in [("as the view reports", (0, 300, 960, 960)), ("the page's fit", (0, 304, 967, 965)),
                ("the window scaled 1170x2532 -> 1179x2556", (0, 300 * fy, 960 * fx, 960 * fy))]:
    print(f"{name}: {score(*g):.3f}")
