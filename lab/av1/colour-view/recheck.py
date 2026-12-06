#!/usr/bin/env python3
"""Post hoc, after the verdict: form a's 4:2:0 loss, uncoded, with the chroma upsampled by nearest neighbour (as forms.py)
and by bilinear interpolation at centred siting (what a renderer may do), inside the colour region and on thin marks.

usage: recheck.py SET_DIR...
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import forms


def bilinear(p, h, w):
    y = (np.arange(h) + .5) / 2 - .5
    x = (np.arange(w) + .5) / 2 - .5
    return ndimage.map_coordinates(p.astype(np.float64), np.meshgrid(y, x, indexing="ij"), order=1, mode="nearest")


for d in map(Path, sys.argv[1:]):
    meta = json.loads((d / "metadata.json").read_text())
    w, h = meta["width"], meta["height"]
    for i in range(meta["frameCount"]):
        orig = np.fromfile(d / f"{i:03d}.raw", np.uint8).reshape(h, w, 3)
        y, cb, cr = forms.ycbcr(orig)
        hb, hr = forms.half(cb), forms.half(cr)
        for up, fn in (("nearest", forms.double), ("bilinear", bilinear)):
            dec = forms.rgb(y, fn(hb, h, w), fn(hr, h, w))
            print(json.dumps(dict(set=d.name, frame=i, upsample=up, **forms.score(orig, dec, "a"))))
