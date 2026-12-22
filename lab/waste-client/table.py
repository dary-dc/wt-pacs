"""The page's table from count.mjs's rows: each resource's floor, its count and their ratio, per visit, median of the
rounds with their range. docs/queue/WASTE-CLIENT/page.md (on claude/work-ledger).

    python3 lab/waste-client/table.py lab/waste-client/rows/2026-12-22.jsonl
"""
import json
import re
import statistics
import sys

PROBE = {"site", "add", "counted", "proto.<computed>", "wrapped", "globalThis.postMessage", "globalThis.<computed>", "proto.postMessage", "bytesOf"}


def target(row, phase, suffix):
    return [t["probe"] or {} for t in row["phases"][phase] if t["url"].endswith(suffix)]


def summed(probes, field, pattern):
    hits = [v for p in probes for k, v in p.get(field, {}).items() if re.search(pattern, k)]
    return sum(h[0] for h in hits), sum(h[1] for h in hits)


def calls(row, file, fn):
    return sum(c["count"] for c in row["coverage"] if c["target"] == "worker" and c["file"] == file and c["fn"] == fn)


def cpu(row, suffix, fns):
    """Busy samples of the targets at `suffix` (idle and the probe's own self samples out), and the inclusive samples of `fns`."""
    busy = inc = 0
    for s in row["samples"]:
        if not s["url"].endswith(suffix):
            continue
        name = s["fn"].split("|", 1)[1]
        if name == "(root)":
            busy += s["inclusive"]
        elif name == "(idle)" or (s["fn"].startswith("|") and name in PROBE):
            busy -= s["self"]
        if s["fn"] in fns:
            inc = max(inc, s["inclusive"]) if len(fns) == 1 else inc + s["inclusive"]
    return busy, inc


def visit(row):
    end = "idle"
    view, dl, dec = (target(row, end, s) for s in ("view-worker.js", "downloader.js", "decoder.js"))
    mb = re.search(r"([\d.]+) MB received", row["telemetry"] or "")
    coded = sum(summed(dl, "msg", r"^to-worker decode$")[1] for _ in [0])
    decodes = summed(dec, "msg", r"^port frame$")[0]
    landed = calls(row, "client/transport/downloader.js", "landed")
    reads = summed(dl, "opfs", r"^arrayBuffer client/transport/cache")[0]
    shows = calls(row, "client/view/controller.js", "show")
    per_frame = sum(summed(p, "msg", k)[0] for p, k in ((dl, r"^to-worker decode$"), (dec, r"^port frame$"), (dec, r"^to-parent done$"), (view, r"^port ack$"), (dl, r"^port cached$")))
    fired = lambda phase: sum(summed(target(row, phase, s), "timerFired", ".")[0] for s in ("/", "view-worker.js", "downloader.js", "decoder.js"))
    copy = lambda pattern: summed(dl, "copy", pattern)[1] / coded if coded else 0
    view_busy, order_cpu = cpu(row, "view-worker.js", {"client/view/controller.js|wantOrder"})
    dl_busy, kept_cpu = cpu(row, "downloader.js", {"client/transport/downloader.js|serveKept"})
    _, store_cpu = cpu(row, "downloader.js", {"client/transport/cache.js|store"})
    mem = row["memory"] if isinstance(row["memory"], dict) else {}
    return {
        "R1 frames on the wire": (landed, row["frames"] if row["label"] == "cold" else 0),
        "R2 MB received": (float(mb.group(1)) if mb else None, round(coded / 1e6, 1) if row["label"] == "cold" else 0),
        "R3 decodes / puts": (decodes, calls(row, "client/view/store.js", "put")),
        "R4 wants sent": (summed(view, "msg", r"^port want$")[0], None),
        "R4 want indices carried": (summed(view, "msg", r"^port want indices$")[1], None),
        "R5 messages a frame": (round(per_frame / decodes, 2) if decodes else None, 4),
        "R6 copies of coded bytes: session take": (round(copy(r"^set client/transport/ts/dist/session.js"), 2), 0),
        "R6 copies: downloader dispatch": (round(copy(r"^slice client/transport/downloader.js"), 2), 1 if row["label"] == "cold" else 0),
        "R6 copies: cache store (file)": (round(copy(r"^set client/transport/cache.js"), 2), 0),
        "R7 hash passes (xxh3 into WASM)": (round(copy(r"^set client/decode/xxh3.js"), 2), 1),
        "R8 wantOrder calls": (calls(row, "client/view/controller.js", "wantOrder"), shows + 2),
        "R8 view worker busy samples, wantOrder inclusive": (order_cpu, view_busy),
        "R9 serveKept calls": (calls(row, "client/transport/downloader.js", "serveKept"), landed + reads + calls(row, "client/transport/downloader.js", "setWant")),
        "R9 serveKept `owed` callbacks": (calls(row, "client/transport/downloader.js", "owed"), None),
        "R9 downloader busy samples, serveKept inclusive": (kept_cpu, dl_busy),
        "R9 downloader busy samples, cache store inclusive": (store_cpu, dl_busy),
        "R10 timers set: stall watch": (summed(dl, "timerSet", r"downloader.js:\d+ watch")[0], None),
        "R10 timers set: decode deadline": (summed(dl, "timerSet", r"downloader.js:\d+ arm")[0], summed(dl, "msg", r"^to-worker decode$")[0]),
        "R11 timers fired while still": (fired("idle") - fired("filled"), 0),
        "R12 MiB held (all)": (round(mem.get("bytes", 0) / 2**20), 256),
        "R13 OPFS writes / reads": (summed(dl, "opfs", r"^createWritable")[0], reads),
    }


def main(path):
    rows = [json.loads(line) for line in open(path)]
    for label in ("cold", "reopen"):
        visits = [visit(r) for r in rows if r["label"] == label]
        print(f"\n### {label}: {len(visits)} rounds, all shown and filled: {all(r['shown'] and r['filled'] for r in rows if r['label'] == label)}\n")
        print("| resource | counted, median (range) | second figure, median |")
        print("| --- | --- | --- |")
        for k in visits[0]:
            a = [v[k][0] for v in visits if v[k][0] is not None]
            b = [v[k][1] for v in visits if v[k][1] is not None]
            rng = f" ({min(a)}–{max(a)})" if a and min(a) != max(a) else ""
            print(f"| {k} | {statistics.median(a) if a else '–'}{rng} | {statistics.median(b) if b else '–'} |")


if __name__ == "__main__":
    main(sys.argv[1])
