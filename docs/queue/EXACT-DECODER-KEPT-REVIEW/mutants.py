import subprocess, sys, pathlib
root = pathlib.Path("/tmp/claude-0/rv")
f = root / "client/transport/downloader.js"
orig = f.read_text()
M = {
 "T3-guard-removed": [("      else if (!isKey(e.data.index)", "      if (!isKey(e.data.index)")],
 "T4-exact-replace-removed": [("  if (d === exact?.decoder) {\n    exact.decoder = spawn(exact.init);\n    for (const i of exact.held) fail(i, reason, true);\n    return void exact.held.clear();\n  }\n", "")],
 "T4-no-respawn": [("    exact.decoder = spawn(exact.init);\n", "")],
 "T4-held-not-failed": [("    for (const i of exact.held) fail(i, reason, true);\n", "")],
 "held-emptied-on-done-only": [("if (d === exact?.decoder) exact.held.delete(e.data.index);", "if (d === exact?.decoder && e.data.kind === \"done\") exact.held.delete(e.data.index);")],
 "F3-drop-removed": [("      if (d === exact?.decoder) cache?.drop(e.data.index);", "      if (d === exact?.decoder) {}")],
 "askExact-decoder-read-early": [("  const stamps = { ask: now(), lastByte: 0, dispatched: 0, decodeStart: 0, decodeEnd: 0 };\n  let bytes = cache", "  const d = exact.decoder;\n  const stamps = { ask: now(), lastByte: 0, dispatched: 0, decodeStart: 0, decodeEnd: 0 };\n  let bytes = cache"), ("  const d = exact.decoder;\n  await d.up;", "  await d.up;")],
}
names = sys.argv[1:] or list(M)
try:
  for name in names:
    s = orig
    for a, b in M[name]:
      assert s.count(a) == 1, (name, a)
      s = s.replace(a, b)
    f.write_text(s)
    try:
      r = subprocess.run(["node", "client/transport/downloader.test.mjs"], cwd=root, capture_output=True, text=True, timeout=180)
      out = r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
      out = "TIMEOUT"; r = None
    fails = [l for l in out.splitlines() if "FAIL" in l or "not ok" in l or l.strip().endswith("failed")]
    print(f"== {name}: exit {r.returncode if r else 'timeout'}")
    for l in fails[:6]: print("   ", l[:260])
finally:
  f.write_text(orig)
