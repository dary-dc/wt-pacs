import subprocess, sys, pathlib
p = pathlib.Path("client/decode/decoder.js"); orig = p.read_text()
M = {
 "brief: first route as exact": ("return { ...again, exact: true, mismatchOn: r.route };", "return { ...r, exact: true };"),
 "first route picture, mismatchOn kept": ("return { ...again, exact: true, mismatchOn: r.route };", "return { ...r, exact: true, mismatchOn: r.route };"),
 "exact flipped": ("return { ...again, exact: true, mismatchOn: r.route };", "return { ...again, exact: false, mismatchOn: r.route };"),
 "mismatchOn dropped": ("return { ...again, exact: true, mismatchOn: r.route };", "return { ...again, exact: true };"),
 "avoid not passed": ("decodeFrame(m.bytes, m, r.route)", "decodeFrame(m.bytes, m, undefined)"),
 "second miss exact": ("return { ...r, exact: false, reason: `${first}; ${again.route}", "return { ...r, exact: true, reason: `${first}; ${again.route}"),
 "second route left out": ("reason: `${first}; ${again.route} gave ${second}`", "reason: `${first}`"),
 "second miss returns second picture": ("return { ...r, exact: false, reason: `${first}; ${again.route}", "return { ...again, exact: false, reason: `${first}; ${again.route}"),
}
try:
  for name,(a,b) in M.items():
    assert orig.count(a)==1, name
    p.write_text(orig.replace(a,b))
    r = subprocess.run(["node","client/decode/decoder.test.mjs"],capture_output=True,text=True)
    fails=[l for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l.upper() or "failed" in l]
    print(f"{name}: exit {r.returncode}; " + " | ".join(fails)[:300])
finally:
  p.write_text(orig)
