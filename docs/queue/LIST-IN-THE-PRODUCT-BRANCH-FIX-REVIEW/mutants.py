import subprocess, sys, pathlib
root = pathlib.Path("/tmp/claude-0/rev")
L, P, S, D = "server/src/transport/link.rs", "server/src/transport/planner.rs", "server/src/transport/server.rs", "client/transport/downloader.js"
M = [
 ("R1 B1: walk at the asks' rank", L, "(Served::Walk { want, place }, _) => walk_priority(want, place),", "(Served::Walk { .. }, _) => take_ask_priority(&mut self.asks),"),
 ("R2 B1: want ignored in the band", L, "let top = want.clamp(1, 1 << 20) * WALK_BAND;", "let top = WALK_BAND + 0 * want;"),
 ("R3 B1: place not reset at a list", P, "                    self.place = 0;\n", ""),
 ("R4 B1: a passed-over frame not counted", P, "            self.place = self.place.saturating_add(1);\n            if self.open.contains(from) || self.open.delivered(from) {\n                continue;\n            }\n", "            if self.open.contains(from) || self.open.delivered(from) {\n                continue;\n            }\n            self.place = self.place.saturating_add(1);\n"),
 ("R5 m2: a delivered frame named ahead", P, " && !self.open.delivered(f)", ""),
 ("R6 M1: list=default or none told under --list-default", S, 'Some("default") => sessions.list_default,', 'Some("default") | None => sessions.list_default,'),
 ("R7 M2: list not said on the opening ask's path", S, "if list && write_fod_msg(&mut send, &FodMsg::List)", "if false && write_fod_msg(&mut send, &FodMsg::List)"),
 ("R8 M2: a stop during the write recorded as delivered", L, "            open.stop(idx);\n            return Ok(());", "            open.deliver(idx, rtt);\n            return Ok(());"),
 ("P1 B2: the list under a keep preset", D, "cfg.list === false || cfg.keepMs > 0;", "cfg.list === false;"),
 ("P2 M2: issueFill not routed to the list", D, "function issueFill() {\n  if (listed()) return void serveWant();\n", "function issueFill() {\n"),
 ("P3 M2: frames a list drops kept in wanted", D, "  for (const i of wanted) if (!wire.includes(i)) wanted.delete(i);\n", ""),
 ("P4 empty want sent at the server's word", D, "  const owed = listSent.session === session ? listSent.frames.filter((i) => wanted.has(i)) : [];\n  if (owed.length === wire.length &&", "  const owed = listSent.frames.filter((i) => wanted.has(i));\n  if (listSent.session === session && owed.length === wire.length &&"),
 ("P5 M1: a default dial offers list=1", D, 'cfg.list === true ? "1" : "default"', '"1"'),
 ("P6 B2: a keep preset takes the server's word", D, "next.onList = () => session === next && !listOff() && serveWant();", "next.onList = () => session === next && cfg.list !== false && serveWant();"),
]
only = sys.argv[1:]
for name, f, old, new in M:
    if only and name.split()[0] not in only: continue
    p = root / f; src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        if f.endswith(".rs"):
            r = subprocess.run(["cargo", "test", "-q", "-p", "series-server"], cwd=root, capture_output=True, text=True)
        else:
            r = subprocess.run(["node", D.replace("downloader.js", "downloader.test.mjs")], cwd=root, capture_output=True, text=True)
        out = r.stdout + r.stderr
        fails = [l.strip()[:160] for l in out.splitlines() if "FAILED" in l or l.startswith("FAIL ") or "Error" in l or "panicked" in l][:3]
        print(f"{name}: {'KILLED' if r.returncode else 'SURVIVES'} (exit {r.returncode}) {fails}", flush=True)
    finally:
        p.write_text(src)
