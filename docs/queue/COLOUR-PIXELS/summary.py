# Classes each frame and clip by protocol.md's rule and prints the shares per stratum, the weighted estimate
# for the 979, the sensitivity to the tolerance, and H1's table. Input: pixels.jsonl.
import json, math, sys
import pandas as pd
from pixels import MARKS, TOLERANCES

TOLERANCE = 2
COLOUR_MODES = 0x0010 | 0x0020 | 0x0100
COLOUR_FLOW = 2


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 2
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def frame_class(share):
    return "grey" if share == 0 else "marks" if share <= MARKS else "colour"


def clip_class(classes):
    seen = set(classes)
    return "grey" if seen == {"grey"} else "grey but for marks" if "colour" not in seen else "colour"


def classify(frames, t):
    f = frames.assign(share=frames.coloured.map(lambda c: c[str(t)]) / frames.pixels)
    f["cls"] = f.share.map(frame_class)
    return f


def main(path, sample):
    frames = pd.read_json(path, lines=True, dtype=False)
    sizes = pd.read_json(sample, lines=True).groupby(["stratum", "form"]).form_size.first()
    f = classify(frames, TOLERANCE)
    clips = f.groupby("key").agg(stratum=("stratum", "first"), form=("form", "first"), series=("series", "first"),
                                 value4=("value4", "first"), regions=("region_types", "first"), cls=("cls", clip_class))
    print(f"frames {len(f)}, clips {len(clips)}, series {clips.series.nunique()}; tolerance {TOLERANCE}\n")
    print("Frames by class, per stratum:")
    print(pd.crosstab(f.stratum, f.cls, margins=True).to_string(), "\n")
    print("Clips by class, per stratum, with the 95 % Wilson interval of each share:")
    for stratum, c in clips.groupby("stratum"):
        n = len(c)
        parts = [f"{k} {(c.cls == k).sum()}/{n} ({100 * (c.cls == k).mean():.0f} %, "
                 f"{100 * wilson((c.cls == k).sum(), n)[0]:.0f}-{100 * wilson((c.cls == k).sum(), n)[1]:.0f})"
                 for k in ("grey", "grey but for marks", "colour")]
        print(f"  {stratum} [{c.series.nunique()} series]: " + "; ".join(parts))
    cell = list(zip(clips.stratum, clips.form))
    weights = pd.Series([sizes[c] for c in cell], clips.index) / clips.groupby(["stratum", "form"]).form.transform("size")
    print("\nThe 979, weighted by stored form (derived):")
    for k in ("grey", "grey but for marks", "colour"):
        print(f"  {k}: {weights[clips.cls == k].sum():.0f} of {weights.sum():.0f}")
    rest = f[f.cls != "grey"]
    inside = rest.apply(lambda r: r.coloured_inside[str(TOLERANCE)] / max(r.inside_pixels, 1), axis=1)
    print("\nOn frames not grey, coloured share (median, p10-p90):")
    for stratum, r in rest.assign(inside=inside).groupby("stratum"):
        print(f"  {stratum}: whole {100 * r.share.median():.2f} % ({100 * r.share.quantile(.1):.2f}-{100 * r.share.quantile(.9):.2f}),"
              f" inside regions {100 * r.inside.median():.2f} % ({100 * r.inside.quantile(.1):.2f}-{100 * r.inside.quantile(.9):.2f})")
    print("\nSensitivity, clips by class at each tolerance (all strata):")
    for t in TOLERANCES:
        c = classify(frames, t).groupby("key").cls.agg(clip_class).value_counts()
        print(f"  {t:>2}: " + ", ".join(f"{k} {c.get(k, 0)}" for k in ("grey", "grey but for marks", "colour")))
    said = clips.apply(lambda c: bool(int(c.value4 or "0", 16) & COLOUR_MODES) or COLOUR_FLOW in c.regions, axis=1)
    print("\nH1, the header's colour modes against the pixels:")
    print(pd.crosstab(said.map({True: "header: colour mode", False: "header: none"}), clips.cls).to_string())
    print("\nValue 4 against the pixels:")
    print(pd.crosstab([clips.stratum, clips.value4], clips.cls).to_string())


if __name__ == "__main__":
    main(*sys.argv[1:])
