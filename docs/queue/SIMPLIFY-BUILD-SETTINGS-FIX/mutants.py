# Each: name, file, old, new, test command. Run from the worktree root; each mutant restored after.
import subprocess, sys
M = [
 ("runEnd crossing a gap", "client/transport/downloader.js", "  while (next(to + 1)) to++;", "  while (next(to + 1) || next(to + 2)) to += next(to + 1) ? 1 : 2;", "node client/transport/downloader.test.mjs"),
 ("waiting for a head 4 ahead", "client/transport/downloader.js", "    if (head === Math.min(...wanted)) return;", "    if (wanted.has(head) && head - Math.min(...wanted) < 4) return;", "node client/transport/downloader.test.mjs"),
 ("no head release", "client/transport/downloader.js", "  const promise = requestOnce(s, index, release);", "  const promise = requestOnce(s, index, undefined);", "node client/transport/downloader.test.mjs"),
 ("no opening run", "client/transport/downloader.js", "    const run = nextRun();", "    const run = null;", "node client/transport/downloader.test.mjs"),
 ("the 12-bit route to WebCodecs", "client/decode/av1.js", "  return payload.depth > 10 ? { refusal: `${payload.depth} bits, over WebCodecs' 10` } : webcodecs(group);", "  return webcodecs(group);", "node client/decode/av1.test.mjs"),
 ("the 12-bit refusal unnamed", "client/decode/av1.js", "  return payload.depth > 10 ? { refusal: `${payload.depth} bits, over WebCodecs' 10` } : webcodecs(group);", "  return payload.depth > 10 ? {} : webcodecs(group);", "node client/decode/av1.test.mjs"),
 ("the levers' refusal removed", "lab/viewer/levers.js", "  if (removed) throw new Error(", "  if (false) throw new Error(", "node lab/viewer/levers.test.mjs"),
 ("adopt() without watch()", "client/transport/downloader.js", "  // A fill riding the dial goes on the wire with it, so its silence is watched from here.\n  watch();\n", "", "bash client/contract/run_browser.sh"),
]
only = sys.argv[1:]
for name, f, old, new, cmd in M:
    if only and not any(o in name for o in only): continue
    src = open(f).read(); assert src.count(old) == 1, (name, src.count(old))
    open(f, "w").write(src.replace(old, new))
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=1800)
        out = (r.stdout + r.stderr)
        fails = [l for l in out.splitlines() if "FAIL" in l or "failed" in l or "Error" in l][:4]
        print(f"{'KILLED' if r.returncode else 'SURVIVED'}: {name} (exit {r.returncode}; {cmd})")
        for l in fails: print("   ", l[:200])
    finally:
        open(f, "w").write(src)
    sys.stdout.flush()
