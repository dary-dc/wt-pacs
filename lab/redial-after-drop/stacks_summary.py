"""Lab only: from held_stacks.sh's spindumps, the GPU process's work queues and every web content worker thread, one
stack each, frames below the thread's entry. Usage: stacks_summary.py <stacks dir>. docs/client/evidence/where-safari-holds-the-asks.md §15"""
import re
import sys
from pathlib import Path


def threads(path):
    proc, cur = None, None
    for line in path.open(errors="replace"):
        if line.startswith("Process:"):
            proc, cur = line.split(None, 1)[1].strip(), None
        elif m := re.match(r"  Thread (0x[0-9a-f]+)\s+(.*)", line):
            cur = {"proc": proc, "head": m.group(2).split("    ")[0], "frames": []}
            yield cur
        elif cur is not None and re.match(r"\s+\*?\d+\s+\S", line):
            cur["frames"].append(re.sub(r" \+ \d+ \(.*?\) \[0x[0-9a-f]+\]", "", re.sub(r"^\s+\*?\d+\s+", "", line.rstrip()))[:200])


for path in sorted(Path(sys.argv[1]).glob("*-GPU-*.txt")):
    gpu = re.search(r"GPU-(\d+)", path.name).group(1)
    print(f"== {path.name.split('-GPU-')[0]}")
    for t in list(threads(path)):
        ours = f"com.apple.WebKit.GPU [{gpu}]" == t["proc"] and "work queue" in t["head"]
        worker = (t["proc"] or "").startswith("com.apple.WebKit.WebContent") and "WebCore: Worker" in t["head"]
        if ours or worker:
            print(f"{t['proc']}  {t['head']}")
            for f in t["frames"][4:]:
                print(f"    {f}")
