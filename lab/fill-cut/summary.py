"""Per arm (cell x frame size): savedMs, the bytes received twice and the re-dial to the frame, median [min ... max]; voids counted."""
import json
import statistics
import sys

CELLS = ["10M-40", "10M-80", "50M-40", "50M-80"]
SIZES = [30_000, 262_144, 1_000_000]


def void(r):
    if r.get("relayVoid"):
        return "relay"
    if r.get("wholeBeforeCut"):
        return "whole before the cut"
    if r.get("failed") or r.get("redialToFrameMs") is None:
        return "no frame"
    return None


def band(values):
    if not values:
        return "—"
    return "%g [%g … %g]" % (round(statistics.median(values), 1), min(values), max(values))


def summary(rows):
    out = ["| cell | bytes | n | voids | received twice, B | re-dial → frame, ms | saved by an offset, ms |",
           "| --- | --- | --- | --- | --- | --- | --- |"]
    for cell in CELLS:
        for size in SIZES:
            arm = [r for r in rows if r["cell"] == cell and r["bytes"] == size]
            if not arm:
                continue
            kept = [r for r in arm if void(r) is None]
            voids = [void(r) for r in arm if void(r)]
            out.append("| %s | %d | %d | %s | %s | %s | %s |" % (
                cell, size, len(kept), ", ".join(sorted(set("%d %s" % (voids.count(v), v) for v in voids))) or "0",
                band([r["receivedBeforeCut"] for r in kept]), band([r["redialToFrameMs"] for r in kept]),
                band([r["savedMs"] for r in kept])))
    return "\n".join(out)


if __name__ == "__main__":
    print(summary([json.loads(line) for line in open(sys.argv[1]) if line.strip()]))
