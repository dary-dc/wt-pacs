"""The page's table from the counted rows: docs/queue/WASTE-DECODE/page.md on claude/work-ledger.

    python3 lab/waste-decode/summary.py lab/waste-decode/rows.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

BUDGET = 256 * 2**20
FRAMES = {"dbts_a1": 56, "dbts_b1": 50}  # docs/FIXTURES.md §AV1 data


def kind(t):
    href = t.get("href", "")
    for k in ("view-worker", "downloader", "decoder"):
        if k in href:
            return k
    return "page" if t.get("type") == "page" and "shown" in t else None


def count(d, key):
    return d.get(key, {}).get("n", 0)


def summarise(r):
    by = defaultdict(list)
    for t in r["targets"]:
        if kind(t):
            by[kind(t)].append(t)
    page, view = by["page"][0], by["view-worker"][0]
    downloaders = by["downloader"]
    decoders = by["decoder"]
    size = next(k for k in view["gl"] if k.startswith("texSubImage2D") and not k.startswith("texSubImage2D 256x"))
    w, h = map(int, size.split()[1].split("x"))
    frames = FRAMES[r["series"].split("-")[0].split(".")[0]]
    sample = w * h * (2 if r["series"].startswith("dbts") else 1)
    budget = min(frames, BUDGET // sample)
    shown = page["shown"]
    switches = sum(1 for k, i in enumerate(shown) if k == 0 or i != shown[k - 1])
    decodes = sum(count(d["got"], "decode") for d in decoders)
    indices = [x[0] for d in decoders for x in d.get("decodes", []) if isinstance(x, list)]
    held = count(view["sent"], "ack")
    coded = sum(d["sent"].get("decode", {}).get("bytes", 0) for d in downloaders)
    into = sum(d["copies"].get("wasm<-js", {}).get("bytes", 0) for d in decoders)
    out = sum(d["copies"].get("js<-wasm", {}).get("bytes", 0) for d in decoders)
    made = sum(d["buffers"]["bytes"] for d in decoders)
    alive = [d for d in decoders]
    gl = view["gl"]
    tables = sum(v["n"] for k, v in gl.items() if k.startswith("texSubImage2D 256x"))
    return {
        "frames N": frames,
        "budget B": budget,
        "sample bytes S": sample,
        "shown events": len(shown),
        "switches": switches,
        "decodes": decodes,
        "distinct frames decoded": len(set(indices)) if indices else "-",
        "frames handed to the view worker": held,
        "coded bytes to decoders ÷ S a decode": round(coded / decodes / sample, 3) if decodes else 0,
        "bytes into a WASM heap ÷ S a decode": round(into / decodes / sample, 3) if decodes else 0,
        "bytes out of a WASM heap ÷ S a decode": round(out / decodes / sample, 3) if decodes else 0,
        "buffers of 64 KiB+ made in decoders ÷ S a decode": round(made / decodes / sample, 3) if decodes else 0,
        "frame uploads": gl.get(size, {}).get("n", 0),
        "frame-size texStorage2D": gl.get(f"texStorage2D {w}x{h}", {}).get("n", 0),
        "table builds and uploads": tables,
        "createTexture": count(gl, "createTexture"),
        "window passes": count(gl, "drawArrays triangles"),
        "place passes": count(gl, "drawArrays strip"),
        "decoders alive at the end": len(alive),
        "decoders that decoded nothing": sum(1 for d in decoders if not count(d["got"], "decode")),
        "WASM bytes held by decoders at the end": sum(sum(d.get("wasm", [])) for d in decoders),
        "view worker ArrayBuffer bytes ÷ min(N,B)·S": round(view["heap"]["backingStorageSize"] / (budget * sample), 3),
    }


def main(path):
    cells = defaultdict(list)
    misses = []
    for line in open(path):
        r = json.loads(line)
        if not r["firstPicture"]:
            misses.append(r["label"])
            continue
        cells[r["label"].rsplit("/", 1)[0]].append(summarise(r))
    names = list(cells)
    print("| resource | " + " | ".join(names) + " |")
    print("| --- |" + " --: |" * len(names))
    for key in cells[names[0]][0]:
        row = []
        for n in names:
            xs = [c[key] for c in cells[n]]
            if "-" in xs:
                row.append("-")
                continue
            m = statistics.median(xs)
            row.append(f"{m:g}" if min(xs) == max(xs) else f"{m:g} ({min(xs):g}–{max(xs):g})")
        print(f"| {key} | " + " | ".join(row) + " |")
    print("\nrounds: " + ", ".join(f"{n} {len(cells[n])}" for n in names) + "; misses (no first picture): " + (", ".join(misses) or "none"))


if __name__ == "__main__":
    main(sys.argv[1])
