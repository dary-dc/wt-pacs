# Reads the sampled frames by byte range and writes, per frame, how many pixels exceed each chroma tolerance,
# over the whole frame and inside the header's ultrasound regions. Output: pixels.jsonl. Method: protocol.md.
import concurrent.futures as cf, io, json, sys
import numpy as np, pydicom
from headers import BUCKET, PIXEL_TAG, get

TOLERANCES = (0, 1, 2, 4, 8, 16)
MARKS = 0.005  # a frame with coloured pixels at most this share of it is "marks", not "colour"


def chroma(frame, photometric):
    f = frame.astype(np.float32)
    if photometric == "YBR_FULL":
        return np.maximum(np.abs(f[..., 1] - 128), np.abs(f[..., 2] - 128))
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    return np.maximum(np.abs(-.1687 * r - .3313 * g + .5 * b), np.abs(.5 * r - .4187 * g - .0813 * b))


def labels(clip):
    buf, _ = get(f"{BUCKET}/{clip['key']}", 0, clip["pixel_offset"] - 1)
    ds = pydicom.dcmread(io.BytesIO(buf), stop_before_pixels=True, force=True)
    regions = [(int(r.RegionDataType), int(r.RegionLocationMinX0), int(r.RegionLocationMinY0),
                int(r.RegionLocationMaxX1), int(r.RegionLocationMaxY1)) for r in ds.get("SequenceOfUltrasoundRegions", [])]
    kinds = ds.get("ImageType", [])
    return (kinds[3] if len(kinds) > 3 else ""), regions


def clip_rows(clip):
    value4, regions = labels(clip)
    h, w = clip["rows"], clip["cols"]
    inside = np.zeros((h, w), bool)
    for _, x0, y0, x1, y1 in regions:
        inside[y0:y1 + 1, x0:x1 + 1] = True
    size = h * w * 3
    out = []
    for i in clip["frames_read"]:
        first = clip["pixel_offset"] + i * size
        raw, _ = get(f"{BUCKET}/{clip['key']}", first, first + size - 1)
        c = chroma(np.frombuffer(raw, np.uint8).reshape(h, w, 3), clip["photometric"])
        out.append(dict(
            key=clip["key"], stratum=clip["stratum"], form=clip["form"], series=clip["series"], frame=i,
            value4=value4, region_types=[r[0] for r in regions], pixels=h * w, inside_pixels=int(inside.sum()),
            max_chroma=float(c.max()),
            coloured={t: int((c > t).sum()) for t in TOLERANCES},
            coloured_inside={t: int((c[inside] > t).sum()) for t in TOLERANCES},
        ))
    return out


def main(sample, out):
    clips = [json.loads(line) for line in open(sample)]
    with cf.ThreadPoolExecutor(8) as pool, open(out, "w") as f:
        for n, rows in enumerate(pool.map(clip_rows, clips), 1):
            for row in rows:
                f.write(json.dumps(row) + "\n")
            f.flush()
            print(n, len(clips), file=sys.stderr, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
