"""Each mutant of lab/phone/viewer_cells.py applied in place, viewer_cells_test.py run, the file restored.
The review's 18 (docs/queue/PHONE-VIEWER-DRIVER-REVIEW/mutate.py; its two plan mutants rewritten for the rotation) and
this fix's own.   python3 mutate.py REPO"""
import pathlib, subprocess, sys
src = pathlib.Path(sys.argv[1]) / "lab/phone"
path = src / "viewer_cells.py"
code = path.read_text()
M = {
 # the review's
 "own tab: listed-before check dropped": ('t.get("id") not in before_ids and ', ''),
 "own tab: nonce check dropped": ('nonce in t.get("url", "") and ', ''),
 "plan: one order for every pair": ('k, r = turns[p % len(arms)], p % len(origins)', 'k, r = 0, 0'),
 "plan: warm-ups last": ('    out = [{"cell": "warm-up", "pair": 0, "origin": o, **a} for a in WARM_UPS for o in origins]\n', '    out = []\n'),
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
 # this fix's
 "B1: no report asked at the fill": ('        fillWanted = true;\n        document.getElementById("report").click();\n', ''),
 "B1: the fill's report in the step's slot": ('if (fillWanted) (fillWanted = false), (seen.fillReport = report);', 'if (false) 0;'),
 "B1: fillView not kept": (', fillView=evaluate(page, FILL_VIEW_JS))', ')'),
 "B1: goodput over the end's bytes": ('(row.get("fillView") or {}).get("bytes")', 'row["report"]["view"]["bytes"]'),
 "M1: any loaded page taken for the viewer": ('if not evaluate(page, "globalThis.__cells?.watching === true"):', 'if False:'),
 "M1: not the viewer not refused": ('if not r["ok"] and r["failure"].startswith(NOT_THE_VIEWER):', 'if False:'),
 "m3: no rotation of the leading arm": ('k, r = turns[p % len(arms)], p % len(origins)', 'k, r = 0, p % len(origins)'),
 "m3: the origins never take turns": ('k, r = turns[p % len(arms)], p % len(origins)', 'k, r = turns[p % len(arms)], 0'),
 "m3: one shuffle for every block": ('f"{seed}:{c}:{p // len(arms)}"', 'f"{seed}:{c}:{p}"'),
 "n2: a garbled answer ends the run": ('TypeError, ValueError, KeyError, OSError', 'TypeError, OSError'),
 "n3: Wi-Fi never refused": ('if browser.state().get("wifi") and not a.wifi:', 'if False:'),
 "n3: --wifi ignored": ('if browser.state().get("wifi") and not a.wifi:', 'if browser.state().get("wifi"):'),
}
try:
    for name, (a, b) in M.items():
        assert code.count(a) == 1, (name, code.count(a))
        path.write_text(code.replace(a, b))
        r = subprocess.run([sys.executable, str(src / "viewer_cells_test.py")], capture_output=True, text=True)
        print(f"{'killed  ' if r.returncode else 'SURVIVED'} {name}", flush=True)
finally:
    path.write_text(code)
