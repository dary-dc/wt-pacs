"""The web view's loads against the Chrome loads beside them, by docs/native/evidence/decoders-in-app-shell.md's rule.

  python3 -I bench_read.py OUT     OUT holds bench.sh's <k>-<arm>.json
"""
import json
import statistics
import sys
from pathlib import Path

BAND = 0.10


def verdict(webview: dict, chromes: list) -> dict:
    """Tie, gap or not isolated, per codec the web view's effective time over the Chrome loads' mean at each count."""
    if not webview.get("isolated") or (webview.get("bench") or {}).get("failure"):
        return {"outcome": "not isolated", "userAgent": webview.get("userAgent"),
                "failure": (webview.get("bench") or {}).get("failure")}
    w = webview["bench"]["reading"]["codecs"]
    cs = [c["bench"]["reading"]["codecs"] for c in chromes]
    codecs, gap = {}, False
    for codec, got in w.items():
        ratios = {n: ms / statistics.mean(c[codec]["effectiveMs"][n] for c in cs) for n, ms in got["effectiveMs"].items()}
        saturation = {c[codec]["saturation"] for c in cs}
        gap |= got["saturation"] not in saturation or any(abs(r - 1) > BAND for r in ratios.values())
        codecs[codec] = {"ratios": {n: round(r, 3) for n, r in ratios.items()}, "saturation": got["saturation"],
                         "chromeSaturation": sorted(saturation)}
    return {"outcome": "gap" if gap else "tie", "codecs": codecs}


def main(out: str) -> None:
    loads = sorted(Path(out).glob("*-*.json"), key=lambda p: int(p.name.partition("-")[0]))
    chromes = [json.loads(p.read_text()) for p in loads if p.stem.endswith("-chrome")]
    for p in loads:
        if p.stem.endswith("-webview"):
            print(json.dumps({"load": p.stem, **verdict(json.loads(p.read_text()), chromes)}))


if __name__ == "__main__":
    main(*sys.argv[1:])
