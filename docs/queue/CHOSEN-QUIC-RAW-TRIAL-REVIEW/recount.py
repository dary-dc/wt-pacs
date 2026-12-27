import hashlib, json, struct, sys, re
from pathlib import Path
from collections import Counter
d = Path(sys.argv[1]).read_bytes()
n = struct.unpack_from("<I", d, 12)[0]
served = [hashlib.sha256(d[o:o+l]).hexdigest() for o, l in (struct.unpack_from("<QI", d, 16+12*i) for i in range(n))]
print("served frames", n)
for run in sorted(Path(sys.argv[2]).glob("run-*")):
    plan = json.loads((run/"visit.json").read_text())
    pin = {k: v["sha256"] for k, v in plan["servers"].items()}
    port = {v["port"]: k for k, v in plan["servers"].items()}
    # independent leaf check: hash the served PEMs ourselves
    import base64
    pemh = {}
    for k in ("product","rooted","other"):
        p = run/"host"/f"{k}.pem"
        if p.exists():
            b = base64.b64decode("".join(l for l in p.read_text().splitlines() if "-----" not in l))
            pemh[k] = hashlib.sha256(b).hexdigest()
    mism = [k for k in pemh if pemh[k] != pin.get(k)]
    tally = Counter()
    for v in sorted(x for x in run.iterdir() if re.fullmatch(r"\d+-[a-z-]+", x.name)):
        arm = v.name.split("-",1)[1]
        f = v/f"{arm}.json"
        if not f.exists(): tally[(arm,"no record")] += 1; continue
        r = json.loads(f.read_text())
        fr = r["frames"]
        exact = sum(1 for i, x in fr.items() if int(i) < n and x["sha256"] == served[int(i)])
        opened = [s for s in r["sessions"] if s["opened"]]
        leaves = {port.get(s.get("port"), "?")+":"+("ok" if s.get("peer_cert_sha256")==pemh.get(port.get(s.get("port"))) else "NO") for s in r["sessions"]}
        tally[(arm, f"exact {exact}/{n} opened {len(opened)}/{len(r['sessions'])} leaf {sorted(leaves)} fail {len(r['failures'])} ref {len(r['refusals'])}")] += 1
    print("==", run.name, "pem!=pin:", mism)
    for k, c in sorted(tally.items()): print(f"  {c}x {k[0]}: {k[1]}")
