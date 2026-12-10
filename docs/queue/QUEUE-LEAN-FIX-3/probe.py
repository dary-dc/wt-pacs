#!/usr/bin/env python3
"""Probe the due-rows scripts on scratch commits of the ledger; usage: probe.py <base-rev> <out>."""
import os, re, subprocess, sys
base, out = sys.argv[1], sys.argv[2]
RV = os.path.dirname(os.path.abspath(__file__))
W = f"{RV}/wt"
SCRIPTS = ["before", "suggest", "new", "mut-no-unread", "mut-numbered-only", "mut-no-indent", "mut-prose-read"]
NEW = "docs/queue-2026-12-12.md"
L = f"`{NEW}`, closes 2026-12-12 23:59 UTC: a probe."
NOW, LATER = "2026-12-10 14:40", "2026-12-11 12:00"
PROBES = [  # label, line inserted before "A new queue file is added here" (or None), now, (old, new) in the section
    ("A unchanged", None, NOW, None),
    ("B unchanged at 12-11 12:00", None, LATER, None),
    ("C 5. new file", f"5. {L}", NOW, None),
    ("D 5. no year", f"5. `{NEW}`, closes 12-12 23:59 UTC.", NOW, None),
    ("E 5. parenthesis", f"5. `{NEW}` (closes 2026-12-12 23:59 UTC).", NOW, None),
    ("F 5. no closing time", f"5. `{NEW}`.", NOW, None),
    ("G 12-09 file no year, at 12-10 14:40", None, NOW, ("closes 2026-12-11 23:59 UTC: transport", "closes 12-11 23:59 UTC: transport")),
    ("H all closed at 12-12 00:00", None, "2026-12-12 00:00", None),
    ("I bullet '* '", f"* {L}", NOW, None),
    ("I2 bullet '- '", f"- {L}", NOW, None),
    ("J '5)'", f"5) {L}", NOW, None),
    ("K indented '   5. '", f"   5. {L}", NOW, None),
    ("L no backticks", f"5. {NEW}, closes 2026-12-12 23:59 UTC.", NOW, None),
    ("M two files, one closing time", f"5. `{NEW}` and `docs/queue-2026-12-13.md`, closes 2026-12-12 23:59 UTC.", NOW, None),
    ("N wrapped: closes on the next line", f"5. `{NEW}`, rows for the weekend;\n   closes 2026-12-12 23:59 UTC.", NOW, None),
    ("O link form", f"5. [the probe](../../{NEW}), closes 2026-12-12 23:59 UTC.", NOW, None),
    ("P bold path", f"5. **`{NEW}`**, closes 2026-12-12 23:59 UTC.", NOW, None),
    ("Q prose names an unlisted queue file, no closing time", f"The rules are `{NEW}`'s.", NOW, None),
    ("R prose names a file and an unrelated closing time", f"The rules are `{NEW}`'s; the window closes 2026-12-12 23:59 UTC.", NOW, None),
    ("S new file listed 5. and named again in prose", f"5. {L}\n\nIts order is `{NEW}`'s.", NOW, None),
]
def run(script, now):
    r = subprocess.run(["python3", "-I", f"{RV}/{script}.py", "HEAD", now], cwd=W, capture_output=True, text=True, env={**os.environ, "TZ": "UTC"})
    o = r.stdout + r.stderr
    rows = len(re.findall(r" \| not before", o)); chk = re.findall(r"^check.*", o, re.M)
    return f"  {script:18} rc={r.returncode} rows={rows:2} probe-row={o.count('PROBE-ROW')} client-rows={len(re.findall(r'^client-2026-12-09 ', o, re.M))} {chk[0][:100] if chk else ''}"
lines = []
for label, line, now, sub in PROBES:
    subprocess.run(["git", "worktree", "remove", "--force", W], cwd="/home/user/wl", capture_output=True)
    subprocess.run(["git", "worktree", "add", "-q", "--detach", W, base], cwd="/home/user/wl", check=True)
    open(f"{W}/{NEW}", "w").write("# probe\n\n## Rows\n\n| row | not before | needs | output | latest |\n| --- | --- | --- | --- | --- |\n| PROBE-ROW | 12-09 00:00 | — | x | 12-12 12:00 |\n")
    p = f"{W}/docs/lines/coordination.md"; s = open(p).read()
    if line:
        a = "\n\nA new queue file is added here"; assert a in s; s = s.replace(a, "\n" + line + a, 1)
    if sub:
        assert s.count(sub[0]) == 1; s = s.replace(*sub)
    open(p, "w").write(s)
    subprocess.run("git add -A && git -c user.name=x -c user.email=x@x commit -qm probe", shell=True, cwd=W, check=True)
    lines.append(f"{label}  (now {now})"); lines += [run(sc, now) for sc in SCRIPTS]
    print(lines[-len(SCRIPTS)-1], flush=True)
subprocess.run(["git", "worktree", "remove", "--force", W], cwd="/home/user/wl")
open(out, "w").write(f"base {base}, scratch commits never pushed, python3 -I, TZ=UTC\n" + "\n".join(lines) + "\n")
