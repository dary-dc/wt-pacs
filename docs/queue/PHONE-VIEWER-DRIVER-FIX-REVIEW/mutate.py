"""PHONE-VIEWER-DRIVER-FIX-REVIEW's own mutants of lab/phone/viewer_cells.py, on the fix's new code: each applied in place,
viewer_cells_test.py run, the file restored.   python3 mutate.py REPO"""
import pathlib, subprocess, sys
src = pathlib.Path(sys.argv[1]) / "lab/phone"
path = src / "viewer_cells.py"
code = path.read_text()
M = {
 "B1: fill report's `at` dropped": ("{ bytes: r.view.bytes, at: r.view.at }", "{ bytes: r.view.bytes, at: null }"),
 "B1: goodput over the navigation's fillMs": ('row["report"].get("fillMs")', 'row.get("fillMs")'),
 "B1: goodput in bytes, not bits": ("bytes_ * 8 / (fill_ms * 1000)", "bytes_ / (fill_ms * 1000)"),
 "B1: goodput guard drops a null bytes check": ("if bytes_ and fill_ms else None", "if fill_ms else None"),
 "B1: fillWanted never reset": ("if (fillWanted) (fillWanted = false), (seen.fillReport = report);", "if (fillWanted) (seen.fillReport = report);"),
 "B1: no wait for the fill's report": ('        wait_for(page, "__cells.fillReport !== null", 10, "the report at the fill")\n', ''),
 "B1: goodput not in --read": (', "goodput to the fill, Mbit/s": goodput(row)}', '}'),
 "M1: the page wait ignores the nonce": ("location.search.includes('run={nonce}') && ", ""),
 "M1: the refusal exits 0": ('            raise SystemExit(f"refused: {o[\'origin\']}', '            print(f"refused: {o[\'origin\']}'),
 "M1: the loaded page not named": ('raise RuntimeError(f"{NOT_THE_VIEWER}: {evaluate(page, LOADED_JS)}")', 'raise RuntimeError(NOT_THE_VIEWER)'),
 "m3: the block's shuffle by pair over 2": ('f"{seed}:{c}:{p // len(arms)}"', 'f"{seed}:{c}:{p // 2}"'),
 "m3: arms rotated, origins fixed by arm": ("for o in origins[r:] + origins[:r]]", "for o in (origins if a is arms[k] else origins[r:] + origins[:r])]"),
 "n1: memory left in kB": ("memory and memory // 1024", "memory"),
 "n2: a ValueError ends the run": ("TypeError, ValueError, KeyError,", "TypeError, KeyError,"),
 "n2: a KeyError ends the run": ("TypeError, ValueError, KeyError,", "TypeError, ValueError,"),
 "n3: Wi-Fi read after the start row": ('    if browser.state().get("wifi") and not a.wifi:\n        raise SystemExit', '    if False:\n        raise SystemExit'),
 "read: figure rounds small values to integers": ('return f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}"', 'return f"{x:.0f}"'),
}
try:
    for name, (a, b) in M.items():
        assert code.count(a) == 1, (name, code.count(a))
        path.write_text(code.replace(a, b))
        r = subprocess.run([sys.executable, str(src / "viewer_cells_test.py")], capture_output=True, text=True)
        print(f"{'killed  ' if r.returncode else 'SURVIVED'} {name}", flush=True)
finally:
    path.write_text(code)
