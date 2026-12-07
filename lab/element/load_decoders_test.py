#!/usr/bin/env python3
"""load_decoders.py's attribution of a decoder to each colour-cell load, on made-up rows and device-log lines."""
import sys

from load_decoders import attribute

failures = []


def check(ok, claim):
    print(f"{'PASS' if ok else 'FAIL'} {claim}")
    if not ok:
        failures.append(claim)


def line(ms, text):
    return f"  {ms / 1000:.3f}  4321  4400 I CCodec  : {text}"


def main():
    """Claims, each a reading protocol A's rule fixes for a load."""
    rows = [dict(round=0, form="y8", path="element", accel=None, wallStart=1_000, wallEnd=2_000, rows=[1, 2]),
            dict(round=0, form="y8", path="webcodecs", accel="prefer-hardware", wallStart=3_000, wallEnd=4_000),
            dict(round=0, form="y8", path="webcodecs", accel="prefer-software", wallStart=5_000, wallEnd=6_000)]
    log = [line(1_200, "setting up 'c2.qti.av1.decoder'"),
           line(2_500, "setting up 'c2.android.av1.decoder'"),
           line(3_300, "Created component [c2.android.av1.decoder]"),
           line(3_400, "unrelated line")]
    loads = attribute(rows, log)
    check([load["decoder"] for load in loads] == ["hardware", "software", "none named"],
          "each load is hardware, software or none named by the lines inside its own span")
    check(loads[0]["decoders"] == ["c2.qti.av1.decoder"], "a line planted between two loads, out of both spans, counts for neither")
    check(attribute(rows[:1], log + [line(1_500, "Created component [c2.android.av1.decoder]")])[0]["decoder"] == "software",
          "a load naming a software decoder beside a hardware one is not hardware")
    check(attribute(rows[:1], [line(2_000, "setting up 'c2.qti.av1.decoder'")])[0]["decoder"] == "hardware",
          "a line at the span's last millisecond belongs to the load")
    check("rows" not in loads[0] and loads[0]["form"] == "y8" and loads[1]["accel"] == "prefer-hardware",
          "a load keeps its cell's names and drops its bulk")
    print(f"{len(failures)} failed" if failures else "all passed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
