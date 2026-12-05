# Draws the clip sample from headers.jsonl (labels only), seeded, before any pixel is read. Output: sample.jsonl.
import json, sys
import numpy as np, pandas as pd

SEED = 20261205
STRATA = [  # (collection, model, clips drawn); within a stratum, proportional to each stored form, one series at most twice where the series allow it
    ("b_mode_and_ceus_liver", "LOGIQE9", 160),
    ("cmb_crc", "EPIQ 7C", 16),
    ("cptac_ucec", "S2000", 6),
]
FRAMES = 16


def frames_read(n):
    return sorted({round(i * (n - 1) / (FRAMES - 1)) for i in range(FRAMES)}) if n > FRAMES else list(range(n))


def main(headers, out):
    d = pd.read_json(headers, lines=True)
    clips = d[(d.frames > 1) & (d.photometric != "MONOCHROME2")].sort_values("key")
    rng = np.random.default_rng(SEED)
    picked = []
    for collection, model, want in STRATA:
        s = clips[(clips.collection == collection) & (clips.model == model)]
        forms = s.groupby(["photometric", "tsuid"]).size()
        quota = (forms / forms.sum() * want).round().astype(int)
        for form, n in quota.items():
            pool = s[(s.photometric == form[0]) & (s.tsuid == form[1])]
            order = pool.iloc[rng.permutation(len(pool))]
            taken = order.groupby("series").head(2).head(n) if order.series.nunique() * 2 >= n else order.head(n)
            picked.append(taken.assign(stratum=f"{collection}/{model}", stratum_size=len(s), form="/".join(form), form_size=len(pool)))
    sample = pd.concat(picked)
    sample["frames_read"] = sample.frames.map(frames_read)
    with open(out, "w") as f:
        for row in sample.to_dict("records"):
            f.write(json.dumps(row) + "\n")
    print(sample.groupby(["stratum", "form"]).agg(n=("key", "size"), series=("series", "nunique"), of=("form_size", "first")))


if __name__ == "__main__":
    main(*sys.argv[1:])
