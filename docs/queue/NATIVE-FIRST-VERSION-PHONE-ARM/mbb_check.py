import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import phone_rows
out = Path(sys.argv[2])
rows = [(7_900_000, "ask", 8, "-", "conn=0"), (8_000_000, "switch", "-", "-", "svc wifi disable"),
        (8_050_000, "netlink", "-", "-", "del_addr"), (8_060_000, "change", "-", "-", "os src=a->b"),
        (8_300_000, "dial", "-", "-", "conn=1"), (8_400_000, "ask", 8, "-", "conn=1"),
        (8_620_000, "last_byte", 8, 600_000, "-"),
        (20_000_000, "switch", "-", "-", "svc wifi enable"), (20_040_000, "netlink", "-", "-", "new_route"),
        (20_041_000, "change", "-", "-", "os src=b->c"), (20_042_000, "dial", "-", "-", "conn=2 socket=2"),
        (20_100_000, "ask", 21, "-", "conn=1"), (20_200_000, "first_byte", 21, "-", "-"),
        (20_260_000, "last_byte", 21, 600_000, "-"), (20_300_000, "keep", "-", "-", "conn=1 frames=[]"),
        (20_310_000, "close", "-", "-", "conn=1"), (21_000_000, "ask", 22, "-", "conn=2"),
        (21_150_000, "last_byte", 22, 600_000, "-"), (30_000_000, "end", "-", "-", "done twice=0 conns=3")]
(out / "c" / "rows.tsv").write_text("t_us\tevent\tframe\tbytes\tnote\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
cyc = {"event": "cycle", "cycle": 0, "block": 0, "ask": "pace", "always_on": 1, "cellular_present": True, "arm": "D1",
       "attempt": 1, "exit": 0, "rows": "c/rows.tsv", "straddles": True}
(out / "rounds.jsonl").write_text(json.dumps(cyc) + "\n")
got = phone_rows.lines(out, cyc)
for g in got: print(g)
back = [g for g in got if g["switch"] == "back"][0]
assert back["frame"] == 21 and back["wait_ms"] == 160 and back["os_ms"] == 40 and back["conns"] == "3", back
print("ok: Wi-Fi back under make-before-break: frame 21 asked on the old connection, its wait 160 ms from its ask")
