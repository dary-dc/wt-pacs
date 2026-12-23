import json, sys
import numpy as np
from PIL import Image
d = sys.argv[1]; S, D, M = 2, 16, 6
v = {(x["runtime"], x["round"], x["visit"]): x for x in json.load(open(f"{d}/verdict.json"))}
for line in open(f"{d}/rows.jsonl"):
    if not line.strip(): continue
    r = json.loads(line)
    for mark in ("before", "return"):
        p = r[mark]["page"]; c = p["controls"]
        stem = f"{d}/shots/{r['runtime']}-{r['round']}-{r['visit']}-{mark}"
        a = np.asarray(Image.open(stem + ".png").convert("RGB")).astype(int)
        b = np.asarray(Image.open(stem + "-readback.png").convert("RGBA")).astype(int)[..., :3]
        h, w, _ = a.shape; sc = w / c["innerWidth"]
        diff = np.abs(a - b).max(axis=2)
        band = np.zeros((h, w), bool); band[round(62 * sc):h - round(40 * sc)] = True
        boxes = {}
        for k in ("slice", "finger", "number"):
            m = np.zeros((h, w), bool)
            x0, y0 = round((c[k]["left"] - M) * sc), round((c[k]["top"] - M) * sc)
            x1, y1 = round((c[k]["left"] + c[k]["width"] + M) * sc), round((c[k]["top"] + c[k]["height"] + M) * sc)
            m[max(y0,0):max(y1,0), max(x0,0):max(x1,0)] = True; boxes[k] = m & band
        outside = band & ~(boxes["slice"] | boxes["finger"] | boxes["number"])
        pt = (diff[outside] <= S).mean()
        cd = {k: round((diff[m] > D).mean(), 4) for k, m in boxes.items()}
        g = v[(r["runtime"], r["round"], r["visit"])]["checks"][mark]["screen"]
        print(r["runtime"], r["round"], r["visit"], mark, f"pt={pt:.5f} (run {g['pictureThrough']})", cd, "run", g["controlsDrawn"], "maxdiff", int(diff[outside].max()), "befret-differ" if False else "")
