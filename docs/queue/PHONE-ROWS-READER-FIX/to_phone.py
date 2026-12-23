"""Build a phone.py-shaped directory from emulated runs: the client's own rows.tsv, a switch row at the first del_addr netlink."""
import json, sys
from pathlib import Path
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
(dst / "rows").mkdir(parents=True, exist_ok=True)
log, n = [], 0
for cell in sorted(src.iterdir()):
    for run in sorted(cell.iterdir()):
        lines = (run / "rows.tsv").read_text().splitlines()
        body = [l.split("\t") for l in lines[1:]]
        nl = [int(c[0]) for c in body if c[1] == "netlink" and c[4] == "del_addr"]
        if not nl:
            continue
        ask = cell.name.rsplit("-", 1)[1]
        arm = run.name.split("-", 1)[1]
        n += 1
        name = f"rows/{n:03d}-{ask}-1-{arm}.tsv"
        body.append([str(nl[0]), "switch", "-", "-", "svc wifi disable"])
        (dst / name).write_text(lines[0] + "\n" + "".join("\t".join(c) + "\n" for c in body))
        log.append({"event": "cycle", "cycle": n, "block": int(run.name.split("-")[0]), "ask": ask, "always_on": 1,
                    "arm": arm, "attempt": 1, "exit": 0, "rows": name, "src": str(run), "cellular_present": True})
(dst / "rounds.jsonl").write_text("".join(json.dumps(r) + "\n" for r in log))
print(n)
