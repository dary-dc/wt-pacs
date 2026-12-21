import subprocess, sys, pathlib
M = {
 "Y1 a media read does not end the silence (B2, as before the fix)": ("src/run.rs", "Net::Read { at } => self.quiet_since = self.quiet_since.max(at),", "Net::Read { .. } => {}"),
 "Y2 only a head's read ends the silence (B2)": ("src/wire.rs", "                    let _ = net.send(Net::Read { at: Instant::now() });\n                    read += n as u64;", "                    read += n as u64;"),
 "Y3 every write restarts the silence (m1)": ("src/run.rs", "        self.rows.row(Instant::now(), event, frame, None, &format!(\"conn={}\", self.conn));", "        self.quiet_since = Instant::now();\n        self.rows.row(Instant::now(), event, frame, None, &format!(\"conn={}\", self.conn));"),
 "Y4 only an old socket's send error is a change (m2)": ("src/run.rs", "if socket == self.sockets && self.args.trigger", "if socket != self.sockets && self.args.trigger"),
 "Y5 the dial row names the bound it meant, not the socket's (X9's guard)": ("src/run.rs", "    let bound = endpoint.local_addr()?.ip();\n", ""),
}
sel = sys.argv[1:] or list(M)
for name in sel:
    f, a, b = M[name]
    p = pathlib.Path("switch-client")/f
    s = p.read_text()
    assert s.count(a) == 1, name
    s2 = s.replace(a, b)
    if name.startswith("Y5"):
        s2 = s2.replace("bind(bound, 0, socket_events.clone())", "bind(source, 0, socket_events.clone())")
    p.write_text(s2)
    try:
        r = subprocess.run(["cargo","test","-q","-p","switch-client"], capture_output=True, text=True, timeout=900)
        out = r.stdout + r.stderr
        fails = [l.strip() for l in out.split("failures:")[-1].splitlines() if __import__("re").fullmatch(r"    [\w:]+", l)] if "failures:" in out else []
        verdict = "killed by " + ",".join(fails) if r.returncode else "SURVIVES"
        if r.returncode and not fails: verdict = "killed (red): " + out[-300:].replace("\n"," | ")
    finally:
        p.write_text(s)
    print(f"{name}: {verdict}", flush=True)
