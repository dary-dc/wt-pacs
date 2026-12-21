M = [
 ("R1 switch command inverted", '"enabled" if WIFI[action] else "disabled"', '"disabled" if WIFI[action] else "enabled"'),
 ("R2 restore disables Wi-Fi", '"set-wifi-enabled", "enabled"], check=False', '"set-wifi-enabled", "disabled"], check=False'),
 ("R3 url not quoted for adb shell", '"-d", shlex.quote(url)', '"-d", url'),
 ("R4 simulated wifi-off sends change only", 'SIMULATED = {"wifi-off": ["close", "change"]', 'SIMULATED = {"wifi-off": ["change"]'),
 ("R5 switch not waited to its time", 'time.sleep(max(0, opened + at_s - time.monotonic()))', 'pass'),
 ("R6 run does not refuse stale tabs", '    if stale:\n', '    if False:\n'),
 ("R7 run skips the transport check", '    check_transport(a.base, a.transport)\n', '\n'),
 ("R8 target without a websocket accepted", ' and t.get("webSocketDebuggerUrl")', ''),
 ("R9 restore not called after a round", '        device.restore()\n        close_tab', '        close_tab'),
 ("R10 not-ready limit ignored", 'if time.monotonic() - opened > 30:', 'if False:'),
 ("R11 close_tab fallback never tried", 'urllib.request.urlopen(f"http://127.0.0.1:{port}/json/close/{target[\'id\']}", timeout=10).close()', 'pass'),
 ("R12 rows written in arm order not round order", 'row = {"round": r,', 'row = {"round": 0,'),
 ("R13 result not read once done", 'row["result"] = evaluate(page, a.result)', 'row["result"] = None'),
]
import subprocess, sys
src = open("orig.py").read()
for name, a, b in M:
    assert src.count(a) >= 1, name
    open("switches.py", "w").write(src.replace(a, b, 1))
    r = subprocess.run([sys.executable, "switches_test.py"], capture_output=True, text=True)
    print(("killed  " if r.returncode else "SURVIVED"), name)
open("switches.py", "w").write(src)
