"""Each mutant: one textual edit of lab/devices/finger.py; finger_test.py run against it. usage: mutate.py DEVICES_DIR"""
import shutil, subprocess, sys, tempfile, pathlib
src = pathlib.Path(sys.argv[1])
M = [
 # fault 1: an ask overtaken before its paint is passed
 ("passed asks counted again (paint on any later pass)", "until = shows[k + 1][1] if k + 1 < len(shows) else float(\"inf\")", "until = float(\"inf\")"),
 ("paint matched by its landing, not its start", "at <= p[4] < until), key=lambda p: p[4]", "at <= p[1] < until), key=lambda p: p[1]"),
 ("NEW: the bound taken from the last ask, not the next", "until = shows[k + 1][1] if k + 1 < len(shows)", "until = shows[-1][1] if k + 1 < len(shows)"),
 ("NEW: a paint landing elsewhere does not restart the stillness", "since = at if i != newest else None", "since = since if i != newest else None"),
 ("stillness never ends once caught up", "since = at if i != newest else None", "since = at"),
 ("stillness counted with nothing asked", "if since is None and newest != shown:", "if since is None:"),
 ("the last stretch, not the longest", "longest = max(longest, at - since)", "longest = at - since"),
 # fault 2: memory of the viewer's own renderer, once
 ("memory of a process by name, not its id", 'device.shell("dumpsys", "meminfo", str(pid))', 'device.shell("dumpsys", "meminfo", "com.android.chrome:sandboxed_process0")'),
 ("NEW: the pid of any frame, a child frame's included", 'for f in ev["args"]["data"]["frames"] if not f.get("parent")', 'for f in ev["args"]["data"]["frames"][::-1]'),
 ("NEW: every TOTAL line summed", 'kib = lambda name: (m := re.search(rf"TOTAL {name}:\\s*([\\d,]+)", report)) and int(m[1].replace(",", ""))', 'kib = lambda name: sum(int(x.replace(",", "")) for x in re.findall(rf"TOTAL {name}:\\s*([\\d,]+)", report)) * 4'),
 # fault 3: each instruction from a slice the script sets
 ("first instruction starts past slice 20", "(lambda n: 0, \"drag slowly down until the line says slice 20", "(lambda n: 30, \"drag slowly down until the line says slice 20"),
 ("fifth starts at its end", "(lambda n: n // 2, \"drag down until the last slice", "(lambda n: n - 1, \"drag down until the last slice"),
 ("NEW: the script never sets the slice before an instruction", 'c.tab.js(f"finger.go({at(n)})")', 'pass'),
 ("NEW: the left-edge drag from the last slice", "(lambda n: 0, \"start a slow drag down at the very left edge", "(lambda n: n - 1, \"start a slow drag down at the very left edge"),
 ("times not from the gesture's start", 't0 = kept.get("since", kept["shows"][0][1] if kept["shows"] else 0)', 't0 = 0'),
]
orig = (src / "finger.py").read_text()
for name, a, b in M:
    if orig.count(a) != 1:
        print(f"{name} -> NOT APPLIED ({orig.count(a)} matches)"); continue
    d = pathlib.Path(tempfile.mkdtemp())
    for f in ("finger.py", "finger_test.py", "release_round.py", "tour.py"):
        shutil.copy(src / f, d / f)
    for f in src.glob("*.py"):
        if not (d / f.name).exists(): shutil.copy(f, d / f.name)
    (d / "finger.py").write_text(orig.replace(a, b))
    r = subprocess.run([sys.executable, "-m", "unittest", "finger_test"], cwd=d, capture_output=True, text=True)
    last = r.stderr.strip().splitlines()[-1]
    print(f"{name} -> {'FAILED' if r.returncode else 'SURVIVED'} ({last})")
