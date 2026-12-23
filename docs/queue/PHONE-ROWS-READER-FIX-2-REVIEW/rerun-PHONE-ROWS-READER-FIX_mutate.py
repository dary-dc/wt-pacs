import shutil, subprocess, sys, tempfile
from pathlib import Path
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("lab/switch-client")
M = [
 ("re-ask restarts the wait", "emulated_rows.py", 'asks = {f: t for t, e, f, b, n in reversed(r) if e == "ask"', 'asks = {f: t for t, e, f, b, n in r if e == "ask"'),
 ("wait from the ask", "emulated_rows.py", '"wait_ms": _ms(t_last, max(t_ask, t_sw))', '"wait_ms": _ms(t_last, t_ask)'),
 ("part zero when absent", "phone_rows.py", 'if switch == "lost" and part:', 'if switch == "lost" and size:'),
 ("first attempt paired", "phone_rows.py", 'if line["attempt"] >= last.get(key, {"attempt": 0})["attempt"]:', 'if key not in last:'),
 ("switches swapped", "phone_rows.py", '{"svc wifi disable": "lost", "svc wifi enable": "back"}', '{"svc wifi disable": "back", "svc wifi enable": "lost"}'),
 ("OS word any netlink", "phone_rows.py", 'e == "netlink" and t >= t_sw), None)', 'e == "netlink"), None)'),
 ("part not divided", "phone_rows.py", 'part=f"{sum(part) / size:.3f}"', 'part=f"{sum(part):.3f}"'),
 # the reviewer's own
 ("fill: earliest-landing frame in flight", "emulated_rows.py", 'frame = max(flying, key=lambda f: last[f][0])', 'frame = min(flying, key=lambda f: last[f][0])'),
 ("fill: switch ignored for in-flight", "emulated_rows.py", 'flying = [f for f in last if first.get(f, 1e9) <= t_sw < last[f][0]]', 'flying = [f for f in last if t_sw < last[f][0]]'),
 ("land from the ask", "emulated_rows.py", '"land_ms": _ms(t_last, t_sw)', '"land_ms": _ms(t_last, max(t_ask, t_sw))'),
 ("pace: latest frame", "emulated_rows.py", 'frame = min((f for f in asks if f in last', 'frame = max((f for f in asks if f in last'),
 ("positive counts ties", "phone_rows.py", 'sum(d > 0 for d in diffs)', 'sum(d >= 0 for d in diffs)'),
 ("part from any broken row, any frame", "phone_rows.py", 'e == "broken" and f == frame]', 'e == "broken"]'),
 ("block dropped from pairing", "phone_rows.py", 'line["arm"], line["block"])', 'line["arm"], 0)'),
 # the fix's own (B1)
 ("arms grouped by the setting", "phone_rows.py", 'groups.setdefault((ask, line["cellular"]', 'groups.setdefault((ask, setting'),
 ("rounds grouped by the setting", "phone_rows.py", 'cellular = line["cellular"] if line["cellular"] == eos["cellular"] else "mixed"', 'cellular = setting'),
 ("presence from D1 alone", "phone_rows.py", 'cellular = line["cellular"] if line["cellular"] == eos["cellular"] else "mixed"', 'cellular = line["cellular"]'),
 ("setting dropped from the round", "phone_rows.py", 'key = (line["ask"], line["setting"],', 'key = (line["ask"], line["cellular"],'),
 ("waits counted as cycles", "phone_rows.py", '{len(waits)}', '{len(group)}'),
 ("os_ms from a netlink before", "phone_rows.py", 'e == "netlink" and t >= t_sw), None)', 'e == "netlink" and t <= t_sw), None)'),
]
for name, f, old, new in M:
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "sc"; shutil.copytree(SRC, d, ignore=shutil.ignore_patterns("rows", "target", "src")); shutil.copy(SRC.parent / "devices" / "phone_net.py", Path(t) / "devices" / "phone_net.py") if (Path(t) / "devices").mkdir() is None else None
        p = d / f; s = p.read_text()
        if s.count(old) != 1: print("NOMATCH", name); continue
        p.write_text(s.replace(old, new))
        res = [subprocess.run([sys.executable, str(d / x)], capture_output=True, text=True).returncode for x in ("phone_rows_test.py", "emulated_rows_test.py")]
        print(("killed " if any(res) else "LIVES  ") + f"{name}  phone_rows_test={res[0]} emulated_rows_test={res[1]}")
