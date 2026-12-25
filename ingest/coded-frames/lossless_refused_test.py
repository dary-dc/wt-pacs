#!/usr/bin/env python3
"""The product's ingest codes HTJ2K and the lossy AV1 view only: asked for lossless AV1, it is refused by name before
any tool is looked for, and nothing is coded.

usage: lossless_refused_test.py   — exits 1 naming what was not refused
"""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ingest  # noqa: E402


def main():
    s = SimpleNamespace(ch=1, hi=255, offset=0, signed=False, n=1)
    try:
        ingest.coded(Path("/nonexistent-build"), s, 1, "av1", 1)
        why = "coded"
    except ingest.Refused as e:
        why = str(e)
    ok = "lossless AV1 is the lab's" in why
    print(f"the product's ingest asked for lossless AV1: {'refused by name' if ok else f'not refused by name ({why})'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
