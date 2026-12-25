"""The PSS and processor ticks of an arm's processes on the emulator, sampled until STOP exists: one JSON line a sample.

  python3 -I sample.py OUT STOP PREFIX...   a process is the arm's when its name starts with a PREFIX
docs/app/evidence/client-cost-emulated.md §What is read
"""
import json
import subprocess
import sys
import time
from pathlib import Path

PERIOD_S = 2


def adb(command: str) -> str:
    return subprocess.run(["adb", "shell", command], capture_output=True, text=True, timeout=60).stdout


def processes(meminfo: str, prefixes) -> dict:
    """`dumpsys meminfo -c`'s `proc,<kind>,<name>,<pid>,<pss KB>,...` lines of the arm's processes, by pid."""
    found = {}
    for line in meminfo.splitlines():
        f = line.strip().split(",")
        if len(f) >= 5 and f[0] == "proc" and f[2].startswith(tuple(prefixes)) and f[3].isdigit() and f[4].isdigit():
            found[int(f[3])] = {"name": f[2], "pid": int(f[3]), "pss_kb": int(f[4])}
    return found


def ticks(stat: str) -> int:
    """utime + stime of one `/proc/<pid>/stat` line, in the device's clock ticks; the name may hold spaces and parentheses."""
    rest = stat[stat.rindex(")") + 2:].split()
    return int(rest[11]) + int(rest[12])


def sample(prefixes) -> dict:
    found = processes(adb("dumpsys meminfo -c"), prefixes)
    if found:
        stats = adb("; ".join(f"echo {p} $(cat /proc/{p}/stat 2>/dev/null)" for p in found))
        for line in stats.splitlines():
            pid, _, stat = line.strip().partition(" ")
            if pid.isdigit() and int(pid) in found and ")" in stat:
                found[int(pid)]["ticks"] = ticks(stat)
    return {"t": round(time.time(), 3), "procs": list(found.values())}


def main(out: str, stop: str, *prefixes: str) -> None:
    with open(out, "a") as f:
        while True:
            t0 = time.monotonic()
            f.write(json.dumps(sample(prefixes)) + "\n")
            f.flush()
            if Path(stop).exists():
                return
            time.sleep(max(0.0, PERIOD_S - (time.monotonic() - t0)))


if __name__ == "__main__":
    main(*sys.argv[1:])
