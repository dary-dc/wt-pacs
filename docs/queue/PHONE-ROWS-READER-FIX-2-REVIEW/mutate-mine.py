"""Rerun with lab/devices/phone_net.py beside the copy, as phone.py imports it. PHONE-ROWS-READER-FIX-2-REVIEW's own mutants of FIX-2's new lines. Run: python3 mutate-mine.py lab/switch-client"""
import shutil, subprocess, sys, tempfile
from pathlib import Path
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("lab/switch-client")
NOTE_FIRST = '''        if cycle.get("straddles") is False:
            out.append({**line, "note": UNSTRADDLED})
            continue
'''
NONE_FIRST = '''        if timed is None:
            out.append({**line, "note": "no frame landed after the switch"})
            continue
'''
M = [
 ("straddles read before nothing landed", "phone_rows.py", NONE_FIRST + NOTE_FIRST, NOTE_FIRST + NONE_FIRST),
 ("E-os's note ignored in pairing", "phone_rows.py", 'if UNSTRADDLED in (line.get("note"), eos.get("note")):', 'if UNSTRADDLED == line.get("note"):'),
 ("apart keyed on D1's presence, not mixed", "phone_rows.py", 'apart[(ask, cellular, switch)] = apart.get((ask, cellular, switch), 0) + 1', 'apart[(ask, line["cellular"], switch)] = apart.get((ask, line["cellular"], switch), 0) + 1'),
 ("a round with only reported pairs not printed", "phone_rows.py", 'for key in sorted(pairs.keys() | apart.keys(), key=str):', 'for key in sorted(pairs.keys(), key=str):'),
 ("cycles column counts reported", "phone_rows.py", "\\t{len(counted)}\\t", "\\t{len(group)}\\t"),
 ("done column counts reported", "phone_rows.py", "sum(g['end'] == 'done' for g in counted)", "sum(g['end'] == 'done' for g in group)"),
 ("settings column from reported too", "phone_rows.py", "settings(g['setting'] for g in counted)", "settings(g['setting'] for g in group)"),
 ("only straddles None read as pace", "phone_rows.py", 'if cycle.get("straddles") is False:', 'if cycle.get("straddles") is not True and cycle["ask"] == "fill":'),
 ("reported but still paired", "phone_rows.py", 'elif "wait_ms" in line and "wait_ms" in eos:', 'if "wait_ms" in line and "wait_ms" in eos:'),
]
for name, f, old, new in M:
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "sc"; shutil.copytree(SRC, d, ignore=shutil.ignore_patterns("rows", "target", "src")); shutil.copy(SRC.parent / "devices" / "phone_net.py", Path(t) / "devices" / "phone_net.py") if (Path(t) / "devices").mkdir() is None else None
        p = d / f; s = p.read_text()
        if s.count(old) != 1: print("NOMATCH", name); continue
        p.write_text(s.replace(old, new))
        res = [subprocess.run([sys.executable, str(d / x)], capture_output=True, text=True).returncode for x in ("phone_rows_test.py", "emulated_rows_test.py")]
        print(("killed " if any(res) else "LIVES  ") + f"{name}  phone_rows_test={res[0]} emulated_rows_test={res[1]}")
