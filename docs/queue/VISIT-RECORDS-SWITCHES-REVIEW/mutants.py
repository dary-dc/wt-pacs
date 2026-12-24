import subprocess, sys
from pathlib import Path
R = Path("/tmp/claude-0/rev")
D = "client/transport/downloader.js"; T = "client/viewer/telemetry.js"
muts = [
 (D, "  if (s === endedSession) return;\n", "", "dedupe removed"),
 (D, "  if (!idle && !resuming) sessionEnded(session);", "  if (!resuming) sessionEnded(session);", "idle change heard"),
 (D, "  if (!idle && !resuming) sessionEnded(session);", "  if (!idle) sessionEnded(session);", "ended while resuming"),
 (D, "  if (!idle && !resuming) sessionEnded(session);", "", "lost() posts no end"),
 (D, "  if (session) sessionEnded(session);\n  try {", "  try {", "live() posts no end"),
 (D, 'cause: closedBy ? "closed" : "silent"', 'cause: "closed"', "silent read as closed"),
 (D, "code: code === undefined ? null : Number(code)", "code: null", "code dropped"),
 (T, "if (w.at <= at) w.record[4]", "w.record[4]", "paint before break ends wait"),
 (T, "      if (owed) waiting.push", "      waiting.push", "unowed waits"),
 (T, "if (list.length === MOST_BREAKS)", "if (list.length > MOST_BREAKS)", "cap off by one"),
 (T, '(type === undefined ? null :', '(type === undefined ? "other" :', "no type read as other"),
 (T, 'LINK_TYPES.includes(type) ? type : "other"', 'type', "any word passes"),
 (T, "    breaksLeftOut: breaks.past,", "    breaksLeftOut: 0,", "left-out not counted"),
]
tests = {D: ["node", "client/transport/downloader.test.mjs"], T: ["node", "--test", "client/viewer/telemetry.test.mjs"]}
for f, old, new, name in muts:
    p = R / f; src = p.read_text()
    assert src.count(old) == 1, name
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(tests[f], cwd=R, capture_output=True, text=True, timeout=600)
        print(("KILLED " if r.returncode else "SURVIVED ") + name)
    finally:
        p.write_text(src)
