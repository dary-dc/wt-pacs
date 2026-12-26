"""An arm's processes on the device, sampled until STOP exists: PSS, processor ticks per process and per thread, the
device's clock; one JSON line a sample. docs/app/evidence/link-total-cost.md §What is read

  python3 -I sample_android.py OUT STOP PREFIX... [-- NATIVE...]
  an app's process is the arm's when its name starts with a PREFIX; a NATIVE is a binary's name (`pidof`), read apart
"""
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app-client-cost"))
from sample import PERIOD_S, adb, processes, ticks  # noqa: E402

THREADS = 'for t in /proc/{p}/task/*; do echo "T {p} ${{t##*/}} $(cat $t/stat 2>/dev/null)"; done'


def native_pids(names) -> dict:
    found = {}
    for name in names:
        for pid in adb(f"pidof {name}").split():
            if pid.isdigit():
                found[int(pid)] = {"name": name, "pid": int(pid), "native": True}
    return found


def pss_kb(rollup: str) -> int | None:
    for line in rollup.splitlines():
        if line.startswith("Pss:"):
            return int(line.split()[1])
    return None


def sample(prefixes, natives) -> dict:
    found = processes(adb("dumpsys meminfo -c"), prefixes)
    for pid, p in native_pids(natives).items():
        p["pss_kb"] = pss_kb(adb(f"cat /proc/{pid}/smaps_rollup"))
        found[pid] = p
    script = "; ".join([f"echo D $(date +%s%3N)"] + [f"echo P {p} $(cat /proc/{p}/stat 2>/dev/null)" for p in found]
                       + [THREADS.format(p=p) for p in found])
    device_ms = None
    for line in adb(script).splitlines():
        kind, _, rest = line.strip().partition(" ")
        if kind == "D" and rest.isdigit():
            device_ms = int(rest)
        elif kind == "P":
            pid, _, stat = rest.partition(" ")
            if pid.isdigit() and int(pid) in found and ")" in stat:
                found[int(pid)]["ticks"] = ticks(stat)
        elif kind == "T":
            pid, _, stat = rest.partition(" ")
            tid = stat.split(" ", 1)[0]
            if pid.isdigit() and int(pid) in found and ")" in stat:
                comm = stat[stat.index("(") + 1:stat.rindex(")")]
                found[int(pid)].setdefault("threads", {})[tid] = [comm, ticks(stat)]
    return {"t": round(time.time(), 3), "device_ms": device_ms, "procs": list(found.values())}


def main(out: str, stop: str, *rest: str) -> None:
    i = rest.index("--") if "--" in rest else len(rest)
    prefixes, natives = rest[:i], rest[i + 1:]
    with open(out, "a") as f:
        while True:
            t0 = time.monotonic()
            f.write(json.dumps(sample(prefixes, natives)) + "\n")
            f.flush()
            if Path(stop).exists():
                return
            time.sleep(max(0.0, PERIOD_S - (time.monotonic() - t0)))


if __name__ == "__main__":
    main(*sys.argv[1:])
