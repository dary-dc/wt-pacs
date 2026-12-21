import subprocess, pathlib, os, sys
S = os.path.dirname(os.path.abspath(__file__))
exec(open(f"{S}/mut.py").read().split("sel = ")[0])
M["Z1 migrate writes its move without rebinding"] = ("src/run.rs", "        if let Err(err) = self.endpoint.rebind_abstract(socket) {", "        if let Err(err) = if self.args.mode == Mode::Migrate { Ok(drop(socket)) } else { self.endpoint.rebind_abstract(socket) } {")
plan = [("X3 source moved before the dial (m2 undone)", "reconnect-os-pace-b-late-35"),
        ("X7 udp_rx added on a failed dial too (m3)", "reconnect-os-pace-b-late-35"),
        ("X5 send error is never a change", "migrate-stall-pace"),
        ("X9 none binds the route's source", "none-os-pace"),
        ("Z1 migrate writes its move without rebinding", "migrate-os-pace")]
for name, cell in plan:
    f, a, b = M[name]
    p = pathlib.Path("switch-client")/f
    s = p.read_text()
    assert s.count(a) == 1, name
    s2 = s.replace("bind(bound, 0, socket_events.clone())", "bind(source, 0, socket_events.clone())") if name.startswith("X9") else s.replace(a, b)
    p.write_text(s2)
    try:
        subprocess.run(["cargo","build","-q","-p","switch-client"], check=True, capture_output=True)
        tag = name.split()[0]
        r = subprocess.run(["switch-client/cells.sh", f"/tmp/claude-0/cellmut-{tag}", cell], capture_output=True, text=True)
        print(f"{name} on {cell}: {'killed' if r.returncode else 'SURVIVES'} | " + r.stdout.strip().replace("\n", " | "), flush=True)
    finally:
        p.write_text(s)
subprocess.run(["cargo","build","-q","-p","switch-client"], check=True, capture_output=True)
