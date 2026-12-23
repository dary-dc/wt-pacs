"""phone_rows.py on to_phone.py's directory against the committed runs.tsv: frame, a_ms, wait_ms, land_ms per run."""
import csv, subprocess, sys
from pathlib import Path
phone_dir, runs_tsv, reader = sys.argv[1:4]
out = subprocess.run([sys.executable, reader, phone_dir], capture_output=True, text=True, check=True).stdout
mine = {}
src = {c["cycle"]: c for c in map(__import__("json").loads, Path(phone_dir, "rounds.jsonl").read_text().splitlines())}
for r in csv.DictReader(out.splitlines(), delimiter="\t"):
    run = Path(src[int(r["cycle"])]["src"])
    mine[(run.parent.name, run.name)] = tuple(r[k] for k in ("frame", "a_ms", "wait_ms", "land_ms"))
same = diff = 0
for r in csv.DictReader(open(runs_tsv), delimiter="\t"):
    key = (r["cell"], r["run"])
    if key in mine:
        if mine[key] == tuple(r[k] for k in ("frame", "a_ms", "wait_ms", "land_ms")):
            same += 1
        else:
            diff += 1; print("DIFF", key, mine[key], [r[k] for k in ("frame", "a_ms", "wait_ms", "land_ms")])
print(f"{same} of {same + diff} runs equal; {len(mine)} read")
