#!/usr/bin/env python3
"""phone_net.py's claims: each logcat line keeps the phone's wall clock in ms, a clock check brackets the phone's read by
two of the host's, a refused `ip monitor` is a row, not silence, the commands ask
for their timestamps, and a missing or hung adb leaves rows and stops nothing. A fake adb stands in for the phone.
Run: python3 lab/devices/phone_net_test.py"""

import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_net  # noqa: E402

FAKE_ADB = """#!/bin/sh
echo "$*" >> "$(dirname "$0")/calls"
case "$*" in
  *date*) echo 1797000000.250000000 ;;
  *logcat*) echo "1797000001.234  1000  1200 D ConnectivityService: Switching to new default network for: x using y"
            echo "--------- beginning of main" ;;
  *ip*) echo "ip: RTNETLINK answers: Permission denied" >&2; exit 2 ;;
esac
"""
failed = 0


def check(ok, what):
    global failed
    print(("ok: " if ok else "FAIL: ") + what)
    failed += not ok


def main():
    with tempfile.TemporaryDirectory() as tmp:
        adb = Path(tmp) / "adb"
        adb.write_text(FAKE_ADB)
        adb.chmod(0o755)
        out = Path(tmp) / "net.jsonl"
        end = phone_net.start([str(adb)], out, every_s=3600)
        time.sleep(0.5)
        end()
        rows = [json.loads(l) for l in out.read_text().splitlines()]
        calls = (Path(tmp) / "calls").read_text().splitlines()
    logcat = [c for c in calls if "logcat" in c]
    check(len(logcat) == 1 and logcat[0].endswith("logcat -v epoch -s ConnectivityService NetworkCallbacks"), f"logcat asked for epoch times from the buffer's start ({logcat})")
    ip = [c for c in calls if " ip " in f" {c} "]
    check(len(ip) == 1 and "TZ=UTC ip -timestamp monitor" in ip[0] and ip[0].endswith(" rule"), f"ip monitor asked for its timestamps in UTC, rules too ({ip})")
    clocks = [r for r in rows if r["source"] == "clock"]
    check(len(clocks) == 2 and all(r["phone_ms"] == 1797000000250.0 for r in clocks), f"a clock check at start and end ({clocks})")
    check(all(r["host_before_ms"] <= r["host_after_ms"] for r in clocks), "each clock check is bracketed by the host's")
    switch = [r for r in rows if "Switching" in r.get("line", "")]
    check(len(switch) == 1 and switch[0]["phone_ms"] == 1797000001234.0, f"the logcat line on the phone's clock in ms ({switch})")
    check(any(r.get("line") == "--------- beginning of main" and "phone_ms" not in r for r in rows), "a line without a time kept unparsed")
    refused = [r for r in rows if r["source"] == "ip" and "exit" in r]
    check(len(refused) == 1 and refused[0]["exit"] == 2 and "Permission denied" in refused[0]["stderr"], f"a refused ip monitor is a row ({refused})")
    check(all("host_ms" in r for r in rows), "every row carries the host's receipt time")
    no_adb()
    hung_adb()
    sys.exit(1 if failed else 0)


def run(adb: str, wait_s: float) -> list:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "net.jsonl"
        end = phone_net.start([adb.format(tmp=tmp)], out, every_s=3600)
        time.sleep(wait_s)
        end()
        return [json.loads(l) for l in out.read_text().splitlines()]


def no_adb():
    """A missing adb stops nothing: each clock check and each follower leaves a row saying so."""
    rows = run("{tmp}/no-such-adb", 0.3)
    clocks = [r for r in rows if r["source"] == "clock"]
    check(len(clocks) == 2 and all("FileNotFoundError" in r.get("refused", "") for r in clocks), f"a missing adb: both clock checks are rows ({clocks})")
    ends = {r["source"] for r in rows if "exit" in r and "FileNotFoundError" in r["stderr"]}
    check(ends == {"logcat", "ip"}, f"a missing adb: each follower is a row ({ends})")


def hung_adb():
    """An `adb shell date` past its timeout is a refused clock row, and the collector goes on."""
    phone_net.ADB_TIMEOUT_S, saved = 0.2, phone_net.ADB_TIMEOUT_S
    with tempfile.TemporaryDirectory() as tmp:
        adb = Path(tmp) / "adb"
        adb.write_text("#!/bin/sh\ncase \"$*\" in *date*) exec sleep 5 ;; esac\n")
        adb.chmod(0o755)
        out = Path(tmp) / "net.jsonl"
        end = phone_net.start([str(adb)], out, every_s=3600)
        end()
        rows = [json.loads(l) for l in out.read_text().splitlines()]
    phone_net.ADB_TIMEOUT_S = saved
    clocks = [r for r in rows if r["source"] == "clock"]
    check(len(clocks) == 2 and all("TimeoutExpired" in r.get("refused", "") for r in clocks), f"a hung adb: both clock checks are rows ({clocks})")


if __name__ == "__main__":
    main()
