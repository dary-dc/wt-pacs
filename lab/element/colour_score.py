#!/usr/bin/env python3
"""Scores colour.mjs's captures as docs/video-containers/evidence/element-colour-match.md §1 says; one JSON row per
browser, set, form and capture on stdout.

usage: colour_score.py FORMS RUN    FORMS is colour.py's OUT, RUN is colour.mjs's OUT
"""
import json
import os
import subprocess
import sys

import numpy as np

COLOURED = 8  # a stored pixel whose max − min over R, G, B exceeds this is inside the colour


def srgb_to_lab(rgb):
    c = rgb / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def ciede2000(lab1, lab2):
    """Sharma, Wu and Dalal (2005), kL = kC = kH = 1."""
    l1, a1, b1 = lab1[..., 0], lab1[..., 1], lab1[..., 2]
    l2, a2, b2 = lab2[..., 0], lab2[..., 1], lab2[..., 2]
    cbar = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    g = 0.5 * (1 - np.sqrt(cbar ** 7 / (cbar ** 7 + 25.0 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360
    h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dl, dc = l2 - l1, c2p - c1p
    dh = h2p - h1p
    dh = np.where(c1p * c2p == 0, 0, np.where(dh > 180, dh - 360, np.where(dh < -180, dh + 360, dh)))
    dH = 2 * np.sqrt(c1p * c2p) * np.sin(np.radians(dh / 2))
    lbar, cbarp = (l1 + l2) / 2, (c1p + c2p) / 2
    hsum = h1p + h2p
    hbar = np.where(c1p * c2p == 0, hsum,
                    np.where(np.abs(h1p - h2p) <= 180, hsum / 2, np.where(hsum < 360, (hsum + 360) / 2, (hsum - 360) / 2)))
    t = (1 - 0.17 * np.cos(np.radians(hbar - 30)) + 0.24 * np.cos(np.radians(2 * hbar))
         + 0.32 * np.cos(np.radians(3 * hbar + 6)) - 0.20 * np.cos(np.radians(4 * hbar - 63)))
    sl = 1 + 0.015 * (lbar - 50) ** 2 / np.sqrt(20 + (lbar - 50) ** 2)
    sc, sh = 1 + 0.045 * cbarp, 1 + 0.015 * cbarp * t
    rt = -2 * np.sqrt(cbarp ** 7 / (cbarp ** 7 + 25.0 ** 7)) * np.sin(np.radians(60 * np.exp(-(((hbar - 275) / 25) ** 2))))
    return np.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dH / sh) ** 2 + rt * (dc / sc) * (dH / sh))


def measures(got, ref, mask=None):
    """got and ref are (n, h, w, 3) uint8; mask selects pixels."""
    if mask is not None:
        got, ref = got[mask], ref[mask]
        if got.size == 0:
            return None
    d = got.astype(np.int16) - ref.astype(np.int16)
    a = np.abs(d)
    mse = float((d.astype(np.float64) ** 2).mean())
    de = ciede2000(srgb_to_lab(ref.astype(np.float64)), srgb_to_lab(got.astype(np.float64)))
    return {"max": [int(a[..., c].max()) for c in range(3)], "mean_abs": round(float(a.mean()), 4),
            "bias": [round(float(d[..., c].mean()), 4) for c in range(3)],
            "share_gt0": round(float((a > 0).mean()), 5), "share_gt2": round(float((a > 2).mean()), 5),
            "psnr": round(10 * np.log10(255 ** 2 / mse), 2) if mse else None,
            "de_mean": round(float(de.mean()), 4), "de_p99": round(float(np.percentile(de, 99)), 4),
            "de_max": round(float(de.max()), 4), "n": int(a.shape[0] if mask is not None else a[..., 0].size)}


def dav1d_planes(path, fmt, w, h):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libdav1d", "-i", path, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", fmt, "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8)


def planes_check(forms, run, tag, set_, form, row0, w, h):
    """Frame 0's VideoFrame planes against libdav1d's, plane by plane: the largest |Δ|."""
    path = os.path.join(run, "raw", tag + ".planes")
    if not os.path.exists(path) or not row0.get("layout"):
        return None
    got = np.fromfile(path, np.uint8)
    fmt = {"I420": "yuv420p", "I444": "yuv444p", "I400": "gray"}.get(row0["format"])
    if fmt is None:
        return {"format": row0["format"], "compared": False}
    ref = dav1d_planes(os.path.join(forms, set_, form + ".mp4"), fmt, w, h)
    cw, ch = (w, h) if fmt == "yuv444p" else ((w + 1) // 2, (h + 1) // 2)
    dims = [(w, h)] + ([] if fmt == "gray" else [(cw, ch), (cw, ch)])
    out, off = [], 0
    for (pw, ph), lay in zip(dims, row0["layout"]):
        g = np.stack([got[lay["offset"] + y * lay["stride"]: lay["offset"] + y * lay["stride"] + pw] for y in range(ph)])
        r = ref[off:off + pw * ph].reshape(ph, pw)
        off += pw * ph
        out.append(int(np.abs(g.astype(int) - r).max()))
    return {"format": row0["format"], "max_per_plane": out}


def main():
    forms, run = sys.argv[1:]
    painted_rows = [json.loads(l) for l in open(os.path.join(run, "painted.jsonl"))]
    for browser in ("chromium", "firefox", "android"):
        rows_file = os.path.join(run, f"{browser}.jsonl")
        if not os.path.exists(rows_file):
            continue
        runs = [json.loads(l) for l in open(rows_file)]
        for set_ in dict.fromkeys(r["set"] for r in runs):
            meta = json.load(open(os.path.join(forms, set_, "set.json")))
            w, h, n = meta["width"], meta["height"], meta["frames"]
            stored = np.fromfile(os.path.join(forms, set_, "stored.rgb"), np.uint8).reshape(n, h, w, 3)
            painted = np.fromfile(os.path.join(run, "raw", set_, "painted.rgba"), np.uint8).reshape(n, h, w, 4)[..., :3]
            colour = (stored.max(axis=3).astype(int) - stored.min(axis=3)) > COLOURED
            for r in (r for r in runs if r["set"] == set_):
                base = {"browser": browser, "version": r["version"], "round": r["round"], "set": set_, "form": r["form"]}
                if r["error"]:
                    print(json.dumps({**base, "error": r["error"]}))
                    continue
                tag = f"{browser}/r{r['round']}/{set_}/{r['form']}"
                # Firefox 155's callback reports the seek position as mediaTime, so a frame is also identified by its pixels.
                wrong = [x["k"] for x in r["rows"] if browser == "chromium" and (x["mediaTime"] is None or abs(x["mediaTime"] - x["k"] / 32) > 1e-6)]
                for capture in ("canvas", "frame"):
                    if capture == "frame" and r["rows"][0].get("frame") != "rgba":
                        print(json.dumps({**base, "capture": capture, "offered": r["rows"][0].get("frame")}))
                        continue
                    got = np.stack([np.fromfile(os.path.join(run, "raw", f"{tag}.f{k}.{capture}.rgba"), np.uint8)
                                    .reshape(h, w, 4)[..., :3] for k in range(n)])
                    # A cine may repeat a frame exactly, so a tie with the frame asked is not a wrong frame.
                    dist = [[float(np.abs(got[k, ::4, ::4].astype(np.int16) - stored[j, ::4, ::4]).mean()) for j in range(n)]
                            for k in range(n)]
                    nearest = [int(np.argmin(d)) for d in dist]
                    wrong = sorted(set(wrong) | {k for k in range(n) if dist[k][k] > min(dist[k]) + 1e-9})
                    keep = [k for k in range(n) if k not in wrong]
                    if not keep:
                        print(json.dumps({**base, "capture": capture, "wrong_frames": wrong, "nearest": nearest}))
                        continue
                    out = {**base, "capture": capture, "wrong_frames": wrong, "colour_space": r["rows"][0].get("colorSpace"),
                           "vs_painted": measures(got[keep], painted[keep]),
                           "vs_stored": measures(got[keep], stored[keep]),
                           "vs_painted_colour": measures(got[keep], painted[keep], colour[keep]) if not meta["grey"] else None}
                    if capture == "frame":
                        out["planes"] = planes_check(forms, run, tag, set_, r["form"], r["rows"][0], w, h)
                    print(json.dumps(out))
            p = painted.astype(int) - stored
            print(json.dumps({"set": set_, "painted_vs_stored": {"max": int(np.abs(p).max()), "values": sorted(set(np.unique(p).tolist()))[:8],
                              "renderer": painted_rows[0]["renderer"]}}))


if __name__ == "__main__":
    main()
