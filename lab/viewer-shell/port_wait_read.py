"""The visits of a port-wait run, per runtime, phase, message kind and join, and the verdict's test:
docs/app/evidence/worker-port-wait-ios.md §Protocol.

    python3 port_wait_read.py OUT/rows.jsonl
"""
import json
import statistics
import sys

JOINS = ("port", "page", "nested")
FLOOR_MS = 0.1


def quantile(values: list[float], q: float) -> float:
    s = sorted(values)
    return s[min(len(s) - 1, int(q * len(s)))]


def cells(rows: list[dict]) -> tuple[dict, list[str]]:
    """{(runtime, phase, kind, join): [one ms per turn a round, the median of its blocks]} and every visit with no result
    or a block missing."""
    out: dict[tuple, list[float]] = {}
    misses = []
    for row in rows:
        result = row["result"]
        page = result.get("page") if isinstance(result, dict) else None
        if not page:
            misses.append(f"{row['runtime']} round {row['round']} {row['join']}: {result if not isinstance(result, dict) else 'no page result'}")
            continue
        per_block = page["turns"] / page["blocks"]
        for phase in page["phases"]:
            if phase["name"] == "warm":
                continue
            for kind in ("ask", "frame"):
                blocks = phase["blocks"][kind]
                if len(blocks) != page["blocks"]:
                    misses.append(f"{row['runtime']} round {row['round']} {row['join']} {phase['name']} {kind}: {len(blocks)} of {page['blocks']} blocks")
                if blocks:
                    out.setdefault((row["runtime"], phase["name"], kind, row["join"]), []).append(statistics.median(blocks) / per_block)
    return out, misses


def verdict(by: dict, runtime: str, phase: str, kind: str) -> dict:
    """The port's excess over the page's join, median of the round medians, and whether it passes the noise: the larger of
    FLOOR_MS and the widest spread of either arm's round medians."""
    port, page = by.get((runtime, phase, kind, "port")), by.get((runtime, phase, kind, "page"))
    if not port or not page:
        return {"excess": None, "noise": None, "beyond": None}
    excess = statistics.median(port) - statistics.median(page)
    noise = max(FLOOR_MS, max(port) - min(port), max(page) - min(page))
    return {"excess": round(excess, 3), "noise": round(noise, 3), "beyond": excess > noise}


def read(rows: list[dict]) -> tuple[list[str], list[str]]:
    by, misses = cells(rows)
    lines = []
    for runtime, phase, kind in sorted({k[:3] for k in by}):
        medians = {j: by.get((runtime, phase, kind, j)) for j in JOINS}
        shown = "  ".join(f"{j} {statistics.median(m):.3f} [{min(m):.3f}–{max(m):.3f}]" if m else f"{j} —" for j, m in medians.items())
        v = verdict(by, runtime, phase, kind)
        lines.append(f"{runtime} {phase:8} {kind:5} ms a turn: {shown}  port−page {v['excess']} noise {v['noise']} beyond {v['beyond']}")
    return lines, misses


def main(path: str) -> None:
    rows = [json.loads(line) for line in open(path) if line.strip()]
    lines, misses = read(rows)
    print("\n".join(lines))
    print(f"misses: {len(misses)}")
    print("\n".join(misses))


if __name__ == "__main__":
    main(sys.argv[1])
