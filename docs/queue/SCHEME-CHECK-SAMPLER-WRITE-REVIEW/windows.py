import sys
sys.path.insert(0, '.')
import slow_sessions as ss, busy_windows as bw
host=sys.argv[1]; rows=bw.log(f"{host}/ticks.log")
for sid,s in ss.sessions(f"{host}/path.jsonl",0).items():
    w=ss.slowest(s)
    if not w: continue
    a,b=w[2]["unix_ms"],w[3]["unix_ms"]
    x,y=max(((x["unix_ms"],y["unix_ms"]) for x,y in zip(s,s[1:]) if a<=x["unix_ms"]<b), key=lambda g:g[1]-g[0])
    print(sid, f"gap {y-x}", "append_row", round(bw.longest_write(rows.get("append_row",[]),x,y)), "row_write", round(bw.longest_write(rows.get("row_write",[]),x,y)))
