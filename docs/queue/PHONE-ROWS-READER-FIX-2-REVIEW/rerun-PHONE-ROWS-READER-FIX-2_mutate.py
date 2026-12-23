"""Rerun with lab/devices/phone_net.py beside the copy, as phone.py imports it. PHONE-ROWS-READER-FIX-2's mutants: B1's own, and the earlier scripts' that no longer match, in their new form."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("lab/switch-client")
M = [
 # B1
 ("straddles not read", "phone_rows.py", 'if cycle.get("straddles") is False:', 'if False:'),
 ("pace taken as unstraddled", "phone_rows.py", 'if cycle.get("straddles") is False:', 'if not cycle.get("straddles"):'),
 ("reported lines counted", "phone_rows.py", 'counted = [g for g in group if g.get("note") != UNSTRADDLED]', 'counted = group'),
 ("reported rounds not counted apart", "phone_rows.py", 'apart[(ask, cellular, switch)] = apart.get((ask, cellular, switch), 0) + 1', 'pass'),
 ("reported column zero", "phone_rows.py", '{len(group) - len(counted)}', '0'),
 ("D1's note ignored in pairing", "phone_rows.py", 'if UNSTRADDLED in (line.get("note"), eos.get("note")):', 'if UNSTRADDLED == eos.get("note"):'),
 # m3: "before" strict, as phone.py's straddled()
 ("fill in flight at the switch's microsecond", "emulated_rows.py", 'first.get(f, 1e9) < t_sw < last[f][0]', 'first.get(f, 1e9) <= t_sw < last[f][0]'),
 # earlier scripts' mutants, adapted to the new lines
 ("fill: switch ignored for in-flight", "emulated_rows.py", 'first.get(f, 1e9) < t_sw < last[f][0]', 't_sw < last[f][0]'),
 ("C0 paired too (m1)", "phone_rows.py", 'if arm != "D1" or not eos:', 'if arm == "E-os" or not eos:'),
 ("done counted as any end", "phone_rows.py", "sum(g['end'] == 'done' for g in counted)", "sum(g['end'] != 'none' for g in counted)"),
 ("land median from waits (m2)", "phone_rows.py", 'lands = [g["land_ms"] for g in counted if "land_ms" in g]', 'lands = [g["wait_ms"] for g in counted if "wait_ms" in g]'),
]
for name, f, old, new in M:
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "sc"; shutil.copytree(SRC, d, ignore=shutil.ignore_patterns("rows", "target", "src")); shutil.copy(SRC.parent / "devices" / "phone_net.py", Path(t) / "devices" / "phone_net.py") if (Path(t) / "devices").mkdir() is None else None
        p = d / f; s = p.read_text()
        if s.count(old) != 1: print("NOMATCH", name); continue
        p.write_text(s.replace(old, new))
        res = [subprocess.run([sys.executable, str(d / x)], capture_output=True, text=True).returncode for x in ("phone_rows_test.py", "emulated_rows_test.py")]
        print(("killed " if any(res) else "LIVES  ") + f"{name}  phone_rows_test={res[0]} emulated_rows_test={res[1]}")
