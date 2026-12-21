#!/usr/bin/env python3
"""phone_net.py's claims: each logcat line keeps the phone's wall clock in ms, a clock check brackets the phone's read by
two of the host's, and a refused `ip monitor` is a row, not silence. A fake adb stands in for the phone.
Run: python3 lab/devices/phone_net_test.py"""

import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_net  # noqa: E402

FAKE_ADB = """#!/bin/sh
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
    clocks = [r for r in rows if r["source"] == "clock"]
    check(len(clocks) == 2 and all(r["phone_ms"] == 1797000000250.0 for r in clocks), f"a clock check at start and end ({clocks})")
    check(all(r["host_before_ms"] <= r["host_after_ms"] for r in clocks), "each clock check is bracketed by the host's")
    switch = [r for r in rows if "Switching" in r.get("line", "")]
    check(len(switch) == 1 and switch[0]["phone_ms"] == 1797000001234.0, f"the logcat line on the phone's clock in ms ({switch})")
    check(any(r.get("line") == "--------- beginning of main" and "phone_ms" not in r for r in rows), "a line without a time kept unparsed")
    refused = [r for r in rows if r["source"] == "ip" and "exit" in r]
    check(len(refused) == 1 and refused[0]["exit"] == 2 and "Permission denied" in refused[0]["stderr"], f"a refused ip monitor is a row ({refused})")
    check(all("host_ms" in r for r in rows), "every row carries the host's receipt time")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
