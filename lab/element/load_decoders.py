#!/usr/bin/env python3
"""The decoder each load of a colour cell used, by protocol A's rule (docs/design/us-element.md §5): the device log's lines
between the load's wall-clock start and end.

usage: load_decoders.py DIR [BROWSER]   reads DIR/<BROWSER>.jsonl (android by default) and DIR/logcat.txt;
                                        writes DIR/<BROWSER>-decoders.jsonl and prints one line a load and the tally.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "devices")]
from hwclip import decoders, hardware_run  # noqa: E402


def attribute(rows, log_lines):
    out = []
    for row in rows:
        names = sorted(decoders(log_lines, row["wallStart"], row["wallEnd"]))
        load = {k: v for k, v in row.items() if not isinstance(v, (list, dict))}
        out.append({**load, "decoders": names, "decoder": "hardware" if hardware_run(names) else "software" if names else "none named"})
    return out


def main(folder, browser="android"):
    folder = Path(folder)
    rows = [json.loads(line) for line in (folder / f"{browser}.jsonl").read_text().splitlines()]
    log = folder / "logcat.txt"
    loads = attribute(rows, log.read_text(errors="replace").splitlines() if log.exists() else [])
    (folder / f"{browser}-decoders.jsonl").write_text("".join(json.dumps(load) + "\n" for load in loads))
    for load in loads:
        cell = " ".join(str(load[k]) for k in ("kind", "set", "form", "unit", "path", "accel") if load.get(k) not in (None, ""))
        print(load.get("round"), cell, load["decoder"], ",".join(load["decoders"]))
    print("tally", dict(Counter(load["decoder"] for load in loads)), "of", len(loads), "loads" + ("" if log.exists() else "; no device log"))


if __name__ == "__main__":
    main(*sys.argv[1:])
