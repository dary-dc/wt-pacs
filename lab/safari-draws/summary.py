"""Each image's rows as one table line an arm: passed of run, the versions, and the failures counted by kind.
Usage: summary.py ROWS_DIR (one directory an image, each holding rows.jsonl and where.txt)"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

for image in sorted(p for p in Path(sys.argv[1]).iterdir() if (p / "rows.jsonl").exists()):
    where = (image / "where.txt").read_text()
    macos = re.search(r"ProductVersion:\s*(\S+)", where)
    safari = re.search(r"Safari (\S+)", where)
    print(f"## {image.name}: macOS {macos and macos[1]}, Safari {safari and safari[1]}")
    rows = [json.loads(line) for line in (image / "rows.jsonl").open()]
    for arm in sorted({r["arm"] for r in rows}):
        mine = [r for r in rows if r["arm"] == arm]
        kinds = Counter(re.sub(r"\d+(\.\d+)?", "N", f)[:90] for r in mine for f in r.get("fails", []))
        versions = sorted({str(r.get("version")) for r in mine})
        print(f"| {arm} | {sum(r['pass'] for r in mine)} of {len(mine)} | {', '.join(versions)} | "
              + "; ".join(f"{k} ×{n}" for k, n in kinds.most_common()) + " |")
