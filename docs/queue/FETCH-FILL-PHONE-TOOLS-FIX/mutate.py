import subprocess, shutil, sys
M = [
 ("noise factor", "abs(median) <= 2 * se", "abs(median) <= se"),
 ("trial wait added", "else s - base for s in silences", "else s for s in silences"),
 ("trial drop_void", '"drop_void": bool(net.get("drop_void"))', '"drop_void": False'),
 ("lost at half", "lost * 2 > len(fills)", "lost * 2 >= len(fills)"),
 ("shorter at half", "shorter * 2 <= len(diffs)", "shorter * 2 < len(diffs)"),
 ("--order split", 'for o in a.order.split(";")', "for o in [a.order]"),
 ("cellular_down call", "held = cellular_down(a.adb, a.cellular_down_s) if a.cellular_down_s else {}", "held = {}"),
 ("holder print", "                if held_in_a_row:\n", "                if False:\n"),
 ("held-stop count", "held_in_a_row >= a.held_stop", "held_in_a_row > a.held_stop"),
 ("held reset", 'held_in_a_row + 1 if held.get("cellular_up") else 0', 'held_in_a_row + 1 if held.get("cellular_up") else held_in_a_row'),
]
src = open("handover.py").read()
shutil.copy("handover.py", "/tmp/handover.py.orig")
try:
    for name, a, b in M:
        assert src.count(a) == 1, name
        open("handover.py", "w").write(src.replace(a, b))
        r = subprocess.run([sys.executable, "-m", "unittest", "handover_test"], capture_output=True, text=True)
        last = r.stderr.strip().splitlines()[-1]
        print(f"{name}: {'killed' if r.returncode else 'SURVIVED'} ({last})")
finally:
    open("handover.py", "w").write(src)
