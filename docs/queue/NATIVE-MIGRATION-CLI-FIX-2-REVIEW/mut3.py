# Mutants of this review: run from lab/ as `python3 mut3.py [NAME...]`; each applied alone, cargo test, restored.
import pathlib, re, subprocess, sys
M = {
 "W1 a head's read does not end the silence": ("src/wire.rs", "                Ok(Some(n)) => {\n                    let _ = net.send(Net::Read { at: Instant::now() });\n                    got += n;", "                Ok(Some(n)) => {\n                    got += n;"),
 "W2 a change does not restart the silence": ("src/run.rs", "        self.move_or_redial(at, why).await;\n        self.quiet_since = Instant::now();", "        self.move_or_redial(at, why).await;"),
 "W3 any socket but the first is a change": ("src/run.rs", "if socket == self.sockets && self.args.trigger", "if socket > 0 && self.args.trigger"),
 "W4 an ask after an idle spell keeps the old quiet": ("src/run.rs", "                if !run.owed() {\n                    run.quiet_since = Instant::now();\n                }\n", ""),
 "W5 the silence fires with nothing owed": ("src/run.rs", "if run.owed() && run.quiet_since.elapsed()", "if run.quiet_since.elapsed()"),
 "W6 --zero-rtt refused only with migrate (n2 undone)": ("src/main.rs", "args.zero_rtt && args.mode != Mode::Reconnect", "args.zero_rtt && args.mode == Mode::Migrate"),
 "W7 a read restarts the silence from its arrival at the loop, not at the reader": ("src/run.rs", "Net::Read { at } => self.quiet_since = self.quiet_since.max(at),", "Net::Read { .. } => self.quiet_since = Instant::now(),"),
}
sel = sys.argv[1:] or list(M)
for name in sel:
    f, a, b = M[name]
    p = pathlib.Path("switch-client") / f
    s = p.read_text()
    assert s.count(a) == 1, name
    p.write_text(s.replace(a, b))
    try:
        r = subprocess.run(["cargo", "test", "-q", "-p", "switch-client"], capture_output=True, text=True, timeout=900)
        out = r.stdout + r.stderr
        tail = out.split("failures:")[-1] if "failures:" in out else ""
        fails = [l.strip() for l in tail.splitlines() if re.fullmatch(r"    [\w:]+", l)]
        verdict = "killed by " + ",".join(fails) if r.returncode else "SURVIVES"
        if r.returncode and not fails:
            verdict = "build/other failure: " + out[-300:].replace("\n", " | ")
    finally:
        p.write_text(s)
    print(f"{name}: {verdict}", flush=True)
