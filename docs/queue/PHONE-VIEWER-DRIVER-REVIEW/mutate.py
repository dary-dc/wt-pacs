import pathlib, shutil, subprocess, sys, tempfile
src = pathlib.Path("/home/user/wt-pacs/lab/phone")
code = (src / "viewer_cells.py").read_text()
M = {
 "own tab: listed-before check dropped": ('t.get("id") not in before_ids and ', ''),
 "own tab: nonce check dropped": ('nonce in t.get("url", "") and ', ''),
 "plan: one order for every pair": ('f"{seed}:{c}:{p}"', 'f"{seed}:{c}"'),
 "plan: warm-ups last": ('out = [{"cell": "warm-up"', 'warm = [{"cell": "warm-up"'),
 "rows: host left in": ('text = text.replace(urllib.parse.urlsplit(url).hostname, name)', 'pass'),
 "radio: first phone, not the data SIM": ('if "mDataRegState=0(" in p', 'if "Phone" or p'),
 "radio: unavailable kept": ('abs(int(m[1])) == UNAVAILABLE', 'False'),
 "measures: over 100 as >=": ('w > 100 for w', 'w >= 100 for w'),
 "measures: phase slice off by one": ('rep["steps"][ph["from"]:ph["to"]]', 'rep["steps"][ph["from"] - 1:ph["to"]]'),
 "url: telemetry=1 added": ('"run": nonce}', '"run": nonce, "telemetry": "1"}'),
 "wipe: telemetry choice send": ('"wt-pacs.telemetry-steps", "keep"', '"wt-pacs.telemetry-steps", "send"'),
 "seen: report click saved, not captured": ('if (!this.download.startsWith("telemetry-")) return click.call(this);', 'return click.call(this);'),
 "evaluate: no retry on a missing context": ('if CONTEXT_LOST not in str(e) or', 'if True or'),
 "resume: failed opens skipped": ('if r.get("kind") == "open" and r["ok"]}', 'if r.get("kind") == "open"}'),
 "stop: never on failures in a row": ('if failed == FAILED_IN_A_ROW:', 'if False:'),
 "budget: no stop": ('if wire_mb(rows) > a.most_mb:', 'if False:'),
 "wipe: leftover files accepted": ('if evaluate(page, WIPE_JS):', 'if evaluate(page, WIPE_JS) and False:'),
 "cache: not disabled": ('page.call("Network.setCacheDisabled", cacheDisabled=True)', 'pass'),
}
for name, (a, b) in M.items():
    assert code.count(a) == 1, (name, code.count(a))
    if name == "plan: warm-ups last":
        mutated = code.replace(a, b).replace("            out += [{**o, \"place\": k}", "            out += [{**o, \"place\": k}").replace("    return out\n\n\ndef key", "    return out + warm\n\n\ndef key").replace("    for c in cells:\n        if c not in CELLS", "    out = []\n    for c in cells:\n        if c not in CELLS", 1)
    else:
        mutated = code.replace(a, b)
    d = pathlib.Path(tempfile.mkdtemp())
    for f in ("viewer_cells_test.py", "devtools.py"):
        shutil.copy(src / f, d / f)
    (d / "viewer_cells.py").write_text(mutated)
    r = subprocess.run([sys.executable, str(d / "viewer_cells_test.py")], capture_output=True, text=True)
    print(f"{'killed  ' if r.returncode else 'SURVIVED'} {name}")
    shutil.rmtree(d)
