#!/usr/bin/env python3
"""rsync's remote shell for a local measurement: runs the server command here and counts the bytes each way.

usage (as rsync -e): count.py HOST CMD...   writes "<to server> <from server>" to $MR2_COUNT at exit
"""
import os
import subprocess
import sys
import threading


def pump(src, dst, total: list) -> None:
    while chunk := os.read(src, 65536):
        total[0] += len(chunk)
        os.write(dst, chunk)


def main() -> None:
    child = subprocess.Popen(sys.argv[2:], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    up, down = [0], [0]

    def upstream() -> None:
        pump(sys.stdin.fileno(), child.stdin.fileno(), up)
        child.stdin.close()

    threading.Thread(target=upstream, daemon=True).start()
    pump(child.stdout.fileno(), sys.stdout.fileno(), down)
    code = child.wait()
    with open(os.environ["MR2_COUNT"], "w") as fh:
        fh.write(f"{up[0]} {down[0]}\n")
    sys.exit(code)


if __name__ == "__main__":
    main()
