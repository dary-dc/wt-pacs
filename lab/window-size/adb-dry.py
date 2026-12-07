#!/usr/bin/env python3
"""`adb shell dumpsys meminfo|battery` and `adb shell cat /proc/PID/stat ...` stood in on this machine for run.mjs's dry run:
each local Chromium renderer's PSS and RSS from /proc/PID/smaps_rollup, printed as dumpsys's summary (RSS section first); the
stat and status files as they are, the stat files' utime and stime 0 under ADB_DRY_CPU=0 (Android's hidepid as the browser sees
it); the battery a fixed 30.0 °C.

    ln -sf "$PWD/lab/window-size/adb-dry.py" target/adb-dry/adb && PATH="$PWD/target/adb-dry:$PATH" ...
"""
import os
import pathlib
import sys


def renderers():
    for p in pathlib.Path("/proc").iterdir():
        try:
            if p.name.isdigit() and b"--type=renderer" in (p / "cmdline").read_bytes():
                kb = {l.split()[0]: int(l.split()[1]) for l in (p / "smaps_rollup").read_text().splitlines()[1:]}
                yield int(p.name), kb["Pss:"], kb["Rss:"]
        except (OSError, KeyError):
            continue


def stat(path):
    try:
        line = pathlib.Path(path).read_text().strip()
    except OSError:
        return
    if path.endswith("/stat") and os.environ.get("ADB_DRY_CPU") == "0":
        head, rest = line.rsplit(") ", 1)
        fields = rest.split(" ")
        fields[11:13] = ["0", "0"]
        line = f"{head}) {' '.join(fields)}"
    print(line)


def main(args):
    if args[1:2] == ["cat"]:
        for path in args[2:]:
            if path.startswith("/proc/"):
                stat(path)
        return
    if args[-1:] == ["battery"]:
        return print("  temperature: 300")
    if args[-1:] != ["meminfo"]:
        sys.exit(f"adb-dry: {' '.join(args)} is not stood in")
    rows = list(renderers())
    for kind, k in (("RSS", 2), ("PSS", 1)):
        print(f"\nTotal {kind} by process:")
        for r in sorted(rows, key=lambda r: -r[k]):
            print(f"    {r[k]:,}K: chromium renderer (pid {r[0]})")
    print()


main(sys.argv[1:])
