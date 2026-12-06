import subprocess, sys, pathlib
p = pathlib.Path("lab/devices/survival.py"); orig = p.read_text()
A = 'owed = CELLS[c]["trigger"] != 0'
B = 'and r.get("ok") and (r.get("owedAtT0") or not owed)'
M = {
 "ok dropped": (B, 'and (r.get("owedAtT0") or not owed)'),
 "owed clause dropped": (B, 'and r.get("ok")'),
 "fill-end exemption dropped": (A, 'owed = True'),
 "owed rule only for O and S (brief's list minus L, H*)": (A, 'owed = c in ("O", "S")'),
 "owed rule for the brief's list O,H1,H2,H3,S (L exempt)": (A, 'owed = c in ("O", "H1", "H2", "H3", "S")'),
 "owed rule extended to I": (A, 'owed = CELLS[c]["trigger"] != 0 or c == "I"'),
 "kind check dropped": ('and r.get("kind") == "run" and r.get("ok")', 'and r.get("ok")'),
 "owedAtT0 None counts as owed": ('(r.get("owedAtT0") or not owed)', '(r.get("owedAtT0") is not False or not owed)'),
}
for name, (a, b) in M.items():
    assert orig.count(a) == 1, name
    p.write_text(orig.replace(a, b))
    r = subprocess.run([sys.executable, "lab/devices/survival_test.py"], capture_output=True, text=True)
    print(("killed  " if r.returncode else "SURVIVED") + "  " + name)
p.write_text(orig)
