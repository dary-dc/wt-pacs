import sys, os, re, collections
root = sys.argv[1]
tot = collections.Counter()
for cell in sorted(os.listdir(root)):
    per = collections.defaultdict(collections.Counter)
    for run in sorted(os.listdir(f"{root}/{cell}")):
        arm = run.split("-", 1)[1]
        rows = [l.rstrip("\n").split("\t") for l in open(f"{root}/{cell}/{run}/rows.tsv")][1:]
        c = per[arm]; c["runs"] += 1
        end = [r for r in rows if r[1] == "end"]
        if end and end[0][4].startswith("done"): c["done"] += 1
        c["dial1"] += any(r[1] == "dial" and r[4].startswith("conn=1") for r in rows)
        c["move"] += any(r[1] == "move" for r in rows)
        c["again"] += sum(r[1] == "again" for r in rows)
        c["runs_again"] += any(r[1] == "again" for r in rows)
        keep = [r for r in rows if r[1] == "keep"]
        if arm == "D1":
            dial = min(int(r[0]) for r in rows if r[1] == "dial" and r[4].startswith("conn=1"))
            closed = [int(r[0]) for r in rows if r[1] == "closed" and r[4].startswith("conn=0")]
            hs1 = [int(r[0]) for r in rows if r[1] == "handshake" and r[4].startswith("conn=1")]
            c["keep_row"] += len(keep) == 1
            kept = [int(x) for x in re.findall(r"\d+", keep[0][4].split("frames=")[1])] if keep else []
            c["kept_nonempty"] += bool(kept)
            lb = {int(r[2]): int(r[0]) for r in rows if r[1] == "last_byte"}
            ok = closed and hs1 and closed[0] > hs1[0] and all(k in lb and dial < lb[k] < closed[0] for k in kept)
            c["close_after_hs_and_kept"] += bool(ok)
            c["kept_reasked_conn1"] += any(r[1] in ("ask", "fill") and r[2] != "-" and int(r[2]) in kept and r[4] == "conn=1" for r in rows)
            c["close_minus_dial_ms_max"] = max(c["close_minus_dial_ms_max"], (closed[0] - dial) // 1000 if closed else 0)
    for arm, c in sorted(per.items()):
        print(cell, arm, dict(c))
