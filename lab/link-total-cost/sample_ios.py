"""The simulator's app, its web view's processes and the natives on this Mac, sampled until STOP exists: resident
memory and processor time in centiseconds, as sample_android.py's lines (`pss_kb` holds RSS here).
docs/app/evidence/link-total-cost.md §What is read

  python3 -I sample_ios.py OUT STOP APP_NAME [NATIVE...]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

PERIOD_S = 2
WEBKIT = ("com.apple.WebKit.WebContent", "com.apple.WebKit.Networking", "com.apple.WebKit.GPU")


def centiseconds(cputime: str) -> int:
    """`ps`'s `time`, [[dd-]hh:]mm:ss.cc."""
    days, _, rest = cputime.rpartition("-")
    parts = [float(p) for p in rest.split(":")]
    s = sum(p * 60 ** i for i, p in enumerate(reversed(parts))) + (int(days) * 86400 if days else 0)
    return round(s * 100)


def arms_own(command: str, app: str, natives) -> str | None:
    """The process's name when it is the arm's: the app, a web view process of a simulator, or a NATIVE."""
    name = command.rsplit("/", 1)[-1]
    if name == app and ".app/" in command:
        return app
    if name in WEBKIT and "CoreSimulator" in command:
        return name
    return name if name in natives else None


def sample(app: str, natives) -> dict:
    out = subprocess.run(["ps", "-A", "-o", "pid=,rss=,time=,comm="], capture_output=True, text=True, timeout=30).stdout
    procs = []
    for line in out.splitlines():
        f = line.split(None, 3)
        if len(f) == 4 and f[0].isdigit() and (name := arms_own(f[3], app, natives)):
            procs.append({"name": name, "pid": int(f[0]), "pss_kb": int(f[1]), "ticks": centiseconds(f[2])})
    return {"t": round(time.time(), 3), "device_ms": round(time.time() * 1000), "procs": procs}


def main(out: str, stop: str, app: str, *natives: str) -> None:
    with open(out, "a") as f:
        while True:
            t0 = time.monotonic()
            f.write(json.dumps(sample(app, natives)) + "\n")
            f.flush()
            if Path(stop).exists():
                return
            time.sleep(max(0.0, PERIOD_S - (time.monotonic() - t0)))


if __name__ == "__main__":
    main(*sys.argv[1:])
