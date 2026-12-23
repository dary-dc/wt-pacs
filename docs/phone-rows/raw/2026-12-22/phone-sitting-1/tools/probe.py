"""Drives the probe's own buttons from the keyboard: relaunch, focus the button by its text and press Enter, wait for a new saved row.
   probe.py isolation | links"""
import os, re, shlex, subprocess, sys, time, html
ADB = shlex.split(os.environ["ADB"])
A, D = "net.wtpacs.appshellprobe", "net.wtpacs.appshellprobe.cleartextdefault"
CELLS = {"W2": [("W2", D, "App page, + Document-Isolation-Policy")], "isolation": [("I4", A, "App page, the client's headers"), ("I1", A, "App page, + Document-Isolation-Policy"),
                       ("I3", A, "App page, + Document-Isolation-Policy, empty allowlist"), ("W2", D, "App page, + Document-Isolation-Policy")],
         "links": [("links", A, "Local links, timed (about 25 min)")]}
def sh(*a, t=30): return subprocess.run(ADB + ["shell", *a], capture_output=True, text=True, timeout=t).stdout
def rows(p): return set(sh(f"ls /sdcard/Android/data/{p}/files/rows/ 2>/dev/null").split())
LABELS = ["App page, the client's headers", "App page, + Document-Isolation-Policy", "App page, + Document-Isolation-Policy, empty allowlist",
          "Local links, timed (about 25 min)", "Page from this URL"]
def focused(pkg):
    """The focused button's label, by its place among the activity's buttons (MainActivity.kt adds them in LABELS' order)."""
    tree = sh("dumpsys", "activity", f"{pkg}/net.wtpacs.appshellprobe.MainActivity")
    flags = re.findall(r"android[.]widget[.]Button[{]\w+ \S+ (\S+) ", tree)
    return LABELS[next((i for i, f in enumerate(flags) if "F" in f), None)] if len(flags) == len(LABELS) and any("F" in f for f in flags) else None
def load(name, pkg, label, limit):
    sh("am", "force-stop", pkg); time.sleep(1)
    sh("am", "start", "-n", f"{pkg}/net.wtpacs.appshellprobe.MainActivity"); before = rows(pkg)
    time.sleep(2)
    # the first two buttons are drawn under the title bar: reached by Tab, pressed by Enter only once the view tree shows it focused
    for _ in range(14):
        at = focused(pkg)
        if at == label: break
        if at is None and _ < 3: time.sleep(1)
        sh("input", "keyevent", "KEYCODE_TAB"); time.sleep(0.4)
    else: return f"{name}: button not focused"
    t0 = time.time(); sh("input", "keyevent", "KEYCODE_ENTER")
    while time.time() - t0 < limit:
        time.sleep(2 if limit < 600 else 15); new = rows(pkg) - before
        if new: return f"{name}: row {sorted(new)} after {time.time()-t0:.0f} s"
    return f"{name}: no row in {limit} s"
what = sys.argv[1]; limit = 60 if what != "links" else 2700
for c in CELLS[what]:
    r = load(*c, limit)
    if what == "isolation" and "row [" not in r: print(r, "- once more", flush=True); r = load(*c, limit)
    print(time.strftime("%H:%M:%SZ", time.gmtime()), r, flush=True)
