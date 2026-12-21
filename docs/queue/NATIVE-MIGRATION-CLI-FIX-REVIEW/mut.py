import subprocess, sys, pathlib
M = {
 "X1 pace tick always resets the silence": ("src/run.rs", "                if !run.owed() {\n                    run.quiet_since = Instant::now();\n                }", "                run.quiet_since = Instant::now();"),
 "X2 first byte does not end the quiet": ("src/run.rs", "                self.quiet_since = self.quiet_since.max(at);\n                self.rows.row(at, \"first_byte\"", "                self.rows.row(at, \"first_byte\""),
 "X3 source moved before the dial (m2 undone)": ("src/run.rs", "        if self.redial(started).await {\n            self.source = source;\n        }", "        self.source = source;\n        self.redial(started).await;"),
 "X4 send error of any socket is a change": ("src/run.rs", "if socket == self.sockets && self.args.trigger", "if self.args.trigger"),
 "X5 send error is never a change": ("src/run.rs", "                    self.change(at, \"send_error\").await;", "                    let _ = at;"),
 "X6 refused fill covers its frame only": ("src/run.rs", "let to = if self.args.ask == Ask::Fill { self.args.frames.1 } else { frame };", "let to = frame;"),
 "X7 udp_rx added on a failed dial too (m3)": ("src/run.rs", "        let old = match opened {", "        self.udp_rx += self.session.connection.stats().udp_rx.bytes;\n        let old = match opened {"),
 "X8 a reconnect re-asks nothing in pace": ("src/run.rs", "                for frame in owed {\n                    self.send(FodMsg::RequestFrame { frame }).await;\n                }", "                let _ = owed;"),
 "X9 none binds the route's source": ("src/run.rs", "let bound = if args.mode == Mode::None { unspecified(server) } else { source };\n", "let bound = if args.mode == Mode::None { unspecified(server) } else { source };\n    let real = source;\n"),
}
sel = sys.argv[1:] or list(M)
for name in sel:
    f, a, b = M[name]
    p = pathlib.Path("switch-client")/f
    s = p.read_text()
    assert s.count(a) == 1, name
    if name.startswith("X9"):
        s2 = s.replace(a, a).replace("bind(bound, 0, socket_events.clone())", "bind(source, 0, socket_events.clone())")
    else:
        s2 = s.replace(a, b)
    p.write_text(s2)
    try:
        r = subprocess.run(["cargo","test","-q","-p","switch-client"], capture_output=True, text=True, timeout=900)
        out = r.stdout + r.stderr
        fails = [l.split()[1] for l in out.splitlines() if l.startswith("test ") and "FAILED" in l]
        verdict = "killed by " + ",".join(fails) if r.returncode else "SURVIVES"
        if r.returncode and not fails: verdict = "build/other failure: " + out[-300:].replace("\n"," | ")
    finally:
        p.write_text(s)
    print(f"{name}: {verdict}", flush=True)
