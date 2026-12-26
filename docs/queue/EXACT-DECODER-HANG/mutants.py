import subprocess, sys
p = "client/transport/downloader.js"
orig = open(p).read()
mutants = {
    "F1: the deadline not armed": [("if (++d.outstanding === 1) arm(d);", "d.outstanding += 1;")],
    "m2: no d.lost check": [("  if (d.lost) return void fail(index, `exact decoder ${d.id} never came up`);\n", "")],
    "m1: decoder read before the wire wait": [("  const d = exact.decoder;\n  await d.up;", "  await d.up;"),
        ("  let bytes = cache?.has(index)", "  const d = exact.decoder;\n  let bytes = cache?.has(index)")],
}
try:
    for name, edits in mutants.items():
        s = orig
        for a, b in edits:
            assert s.count(a) == 1, (name, a)
            s = s.replace(a, b)
        open(p, "w").write(s)
        r = subprocess.run(["timeout", "300", "node", "downloader.test.mjs"], cwd="client/transport", capture_output=True, text=True)
        fails = [l[:160] for l in r.stdout.splitlines() + r.stderr.splitlines() if l.startswith("FAIL")]
        print(f"## {name}: exit {r.returncode}")
        for l in fails: print("  " + l)
finally:
    open(p, "w").write(orig)
