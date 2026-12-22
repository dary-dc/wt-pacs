import subprocess
src=open('viewer_cells.py').read()
muts=[
 ("B1 any sandboxed_process", "'$2 ~ /^com[.]android[.]chrome:sandboxed_process/ {print $1}'", "'/sandboxed_process/ {print $1}'"),
 ("M1 no check in drive", "            cool_down(browser, write)\n", ""),
 ("M1 hot at 40", "hot <= HOT_C", "hot < HOT_C"),
 ("M1 none read", "if hot is None or hot <= HOT_C", "if hot is not None and hot <= HOT_C"),
 ("M1 no pause row", '    write({"kind": "pause"', '    0 and write({"kind": "pause"'),
 ("M1 no wait", "        sleep(COOL_POLL_S)\n        now = browser", "        now = browser"),
 ("fill bound", "'shared goes' if fill[0] > 0", "'shared goes' if fill[1] > 0"),
 ("void removal", "        pairs = [p for p in pairs if p not in both_killed]\n", ""),
 ("setdefault", "first.setdefault((r[\"pair\"], r[\"arm\"]), r)", "first[(r[\"pair\"], r[\"arm\"])] = r"),
 ("ok or killed", " and (r[\"ok\"] or killed(r)):", ":"),
 ("decoders 3", "return min(3, (row[\"report\"].get(\"device\") or {}).get(\"cores\") or 3)", "return 3"),
 ("mem >=", "mem[0] > 0)", "mem[0] >= 0)"),
 ("linkFrames", 'view.get("linkFrames")', '(row["report"].get("frames") or {}).get("received")'),
 ("b1 range", "lo <= cached[\"dbts_b1\"] <= hi", "True"),
 ("spread", "spread > MOST_MEGAPIXEL_SPREAD", "spread > 0.3"),
 ("floor", "x > MOST_FLOOR_OF_FILL", "x > 10"),
 ("floor decoders", "d * n / decoders(row) / fill", "d * n / fill"),
 ("gap median", '"PSS samples: median gap, s": gaps and statistics.median(gaps)', '"PSS samples: median gap, s": gaps and statistics.mean(gaps)'),
 ("gap max", 'gaps and max(gaps)', 'gaps and gaps[-1]+0.1'),
]
try:
    for name,a,b in muts:
        assert src.count(a)==1,(name)
        open('viewer_cells.py','w').write(src.replace(a,b))
        try:
            r=subprocess.run(["python3","-m","unittest","viewer_cells_test"],capture_output=True,text=True,timeout=60).returncode
        except subprocess.TimeoutExpired:
            r="hang"
        print(("killed  " if r else "SURVIVED"), name, "" if r in (0,1) else r, flush=True)
finally:
    open('viewer_cells.py','w').write(src)
