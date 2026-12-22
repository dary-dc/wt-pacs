import subprocess, shutil, sys, os
src = "/tmp/pdm/lab/phone/viewer_cells.py"
orig = open(src).read()
M = [
 ("B1 any app's sandboxed", "$2 ~ /^com[.]android[.]chrome:sandboxed_process/", "/sandboxed_process/"),
 ("B1 unanchored", "/^com[.]android[.]chrome:sandboxed_process/", "/com[.]android[.]chrome/"),
 ("B1 $0 column", "'$2 ~ /^com", "'$0 ~ /com"),
 ("M1 > to >=", "hot is None or hot <= HOT_C", "hot is None or hot < HOT_C"),
 ("M1 never pause", "if hot is None or hot <= HOT_C:", "if True:"),
 ("M1 wait cond", "while now is not None and now >= COOL_C:", "while now is not None and now > COOL_C + 1:"),
 ("M1 no row", "    write({\"kind\": \"pause\"", "    0 and write({\"kind\": \"pause\""),
 ("M1 no call", "            cool_down(browser, write)\n", "            pass\n"),
 ("M1 every open", "        if (o[\"cell\"], o[\"pair\"]) != pair:", "        if True:"),
 ("M1 COOL 38->40", "HOT_C, COOL_C, COOL_POLL_S = 40, 38, 30", "HOT_C, COOL_C, COOL_POLL_S = 40, 40, 30"),
 ("fill[0]->fill[1]", "'shared goes' if fill[0] > 0", "'shared goes' if fill[1] > 0"),
 ("void removal", "        pairs = [p for p in pairs if p not in both_killed]\n", ""),
 ("setdefault->overwrite", "first.setdefault((r[\"pair\"], r[\"arm\"]), r)", "first[(r[\"pair\"], r[\"arm\"])] = r"),
 ("ok or killed dropped", " and (r[\"ok\"] or killed(r)):", ":"),
 ("decoders 3", "return min(3, (row[\"report\"].get(\"device\") or {}).get(\"cores\") or 3)", "return 3"),
 ("mem >=", "mem[0] > 0):", "mem[0] >= 0):"),
 ("mem clause dropped", " and mem[0] > 0):", "):"),
 ("all() dropped", "if not (all(x > 0 for x in lower) and mem[0] > 0):", "if not (mem[0] > 0):"),
 ("linkFrames->received", "got, n = view.get(\"bytes\"), view.get(\"linkFrames\")", "got, n = view.get(\"bytes\"), (row[\"report\"].get(\"frames\") or {}).get(\"received\")"),
 ("b1 range hi", "(78, 109), 0.25, 0.8", "(78, 120), 0.25, 0.8"),
 ("b1 range lo", "(78, 109), 0.25, 0.8", "(70, 109), 0.25, 0.8"),
 ("spread 25->35", "(78, 109), 0.25, 0.8", "(78, 109), 0.35, 0.8"),
 ("floor 0.8->0.9", "(78, 109), 0.25, 0.8", "(78, 109), 0.25, 0.9"),
 ("spread > -> >=", "spread > MOST_MEGAPIXEL_SPREAD", "spread >= MOST_MEGAPIXEL_SPREAD"),
 ("floor no decoders", "return d * n / decoders(row) / fill", "return d * n / fill"),
 ("cached arm->any", "if r[\"arm\"] == \"cached\" and r.get(\"series\") == s", "if r.get(\"series\") == s"),
 ("megapixel a1 dims", "\"dbts_a1\": 1142 * 1785", "\"dbts_a1\": 1142 * 1142"),
 ("b1 inside <= -> <", "inside = lo <= cached[\"dbts_b1\"] <= hi", "inside = lo < cached[\"dbts_b1\"] < hi"),
 ("gap median->min", "\"PSS samples: median gap, s\": gaps and statistics.median(gaps)", "\"PSS samples: median gap, s\": gaps and min(gaps)"),
 ("gap max->median", "\"PSS samples: longest gap, s\": gaps and max(gaps)", "\"PSS samples: longest gap, s\": gaps and statistics.median(gaps)"),
 ("decode_predictions unread", "crossover(opens) + decode_predictions(opens) +", "crossover(opens) +"),
 ("own ok dropped", "r[\"cell\"] == \"E\" and r[\"ok\"] and r[\"origin\"] == o]", "r[\"cell\"] == \"E\" and r[\"origin\"] == o]"),
]
try:
    for name, a, b in M:
        if orig.count(a) != 1:
            print(f"NOTAPPLIED {name} ({orig.count(a)})"); continue
        open(src, "w").write(orig.replace(a, b))
        r = subprocess.run([sys.executable, "-m", "unittest", "viewer_cells_test"], cwd="/tmp/pdm/lab/phone", capture_output=True, text=True, timeout=300)
        print(("killed  " if r.returncode else "SURVIVED"), name)
finally:
    open(src, "w").write(orig)
