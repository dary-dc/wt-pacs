import shutil, subprocess, sys, tempfile
from pathlib import Path
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("lab/switch-client")
M = [
 ("presence read from the setting", "phone_rows.py", '"cellular": int(cycle["cellular_present"])', '"cellular": int(cycle["always_on"])'),
 ("presence from E-os alone", "phone_rows.py", 'cellular = line["cellular"] if line["cellular"] == eos["cellular"] else "mixed"', 'cellular = eos["cellular"]'),
 ("C0 paired too", "phone_rows.py", 'if arm == "D1" and', 'if arm != "E-os" and'),
 ("done counted as any end", "phone_rows.py", "sum(g['end'] == 'done' for g in group)", "sum(g['end'] != 'none' for g in group)"),
 ("land median from waits", "phone_rows.py", 'lands = [g["land_ms"] for g in group if "land_ms" in g]', 'lands = [g["wait_ms"] for g in group if "wait_ms" in g]'),
 ("fill in flight strict at the switch", "emulated_rows.py", 'first.get(f, 1e9) <= t_sw < last[f][0]', 'first.get(f, 1e9) < t_sw < last[f][0]'),
 ("fill: no frame in flight falls to none", "emulated_rows.py", 'if flying else min((f for f in last if last[f][0] > t_sw),', 'if flying else min((f for f in last if last[f][0] > 1e18),'),
 ("fill wait from the first byte", "emulated_rows.py", '        t_ask = t_sw\n', '        t_ask = first.get(frame, t_sw)\n'),
 ("settings column unsorted single", "phone_rows.py", 'return ",".join(sorted({str(v) for v in values}))', 'return str(next(iter(values)))'),
 ("pair across settings", "phone_rows.py", 'eos = last.get((ask, setting, switch, "E-os", block), {})', 'eos = next((v for k, v in last.items() if k[0] == ask and k[2:] == (switch, "E-os", block)), {})'),

]
for name, f, old, new in M:
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "sc"; shutil.copytree(SRC, d, ignore=shutil.ignore_patterns("rows", "target", "src")); shutil.copy(SRC.parent / "devices" / "phone_net.py", Path(t) / "devices" / "phone_net.py") if (Path(t) / "devices").mkdir() is None else None
        p = d / f; s = p.read_text()
        if s.count(old) != 1: print("NOMATCH", name); continue
        p.write_text(s.replace(old, new))
        res = [subprocess.run([sys.executable, str(d / x)], capture_output=True, text=True).returncode for x in ("phone_rows_test.py", "emulated_rows_test.py")]
        print(("killed " if any(res) else "LIVES  ") + f"{name}  phone_rows_test={res[0]} emulated_rows_test={res[1]}")
