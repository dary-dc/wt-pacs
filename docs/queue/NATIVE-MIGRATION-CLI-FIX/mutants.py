# name, file, [(old, new), ...]
M = [
 ("R1-os-any-netlink", "run.rs", [("route_source(self.server).is_ok_and(|s| s != self.source)", "route_source(self.server).is_ok()")]),
 ("R2-silence-not-owed", "run.rs", [("if run.owed() && run.quiet_since.elapsed()", "if run.quiet_since.elapsed()")]),
 ("R3-closed-any-conn", "run.rs", [("if conn == self.conn && self.args.trigger == Trigger::Stall", "if self.args.trigger == Trigger::Stall")]),
 ("R4-fill-from-first", "run.rs", [("(Ask::Fill, Some(&from)) => self.send(FodMsg::StreamFrames { from: Some(from)", "(Ask::Fill, Some(&_from)) => self.send(FodMsg::StreamFrames { from: Some(self.args.frames.0)")]),
 ("R7-zero-rtt-ignored", "run.rs", [("wire::open(connecting, self.args.zero_rtt, self.conn", "wire::open(connecting, false, self.conn")]),
 ("R8-silence-not-restarted-at-change", "run.rs", [("        self.move_or_redial(at, why).await;\n        self.quiet_since = Instant::now();", "        self.move_or_redial(at, why).await;")]),
 ("B1-silence-from-last-byte", "run.rs", [("                if !run.owed() {\n                    run.quiet_since = Instant::now();\n                }\n", "")]),
 ("M1-ask-stamped-at-tick", "run.rs", [
    ("    udp_rx: u64,\n}", "    udp_rx: u64,\n    stamp: Option<Instant>,\n}"),
    ("        udp_rx: 0,\n    };", "        udp_rx: 0,\n        stamp: None,\n    };"),
    ("            _ = pace.tick(), if", "            at = pace.tick(), if"),
    ("                run.asked.push(frame);\n", "                run.asked.push(frame);\n                run.stamp = Some(at.into_std());\n"),
    ("self.rows.row(Instant::now(), event, frame", "self.rows.row(self.stamp.take().unwrap_or_else(Instant::now), event, frame")]),
 ("m1-refusal-re-asked", "run.rs", [("self.refused.extend(frame..=to);", "self.asked.retain(|f| *f != frame); let _ = to;")]),
 ("m1-fill-refusal-one-frame", "run.rs", [("let to = if self.args.ask == Ask::Fill { self.args.frames.1 } else { frame };", "let to = frame;")]),
 ("C0-none-bound", "run.rs", [("let bound = if args.mode == Mode::None { unspecified(server) } else { source };", "let bound = { let _ = unspecified; source };")]),
 ("C0-none-acts", "run.rs", [("        if self.args.mode == Mode::None {\n            self.source = source;\n            return;\n        }\n", "")]),
 ("E-send-through-quinn", "path.rs", [("match self.state.try_send((&self.sender).into(), transmit) {", "match self.inner.try_send(transmit) {")]),
 ("E-first-send-error-only", "path.rs", [("                let _ = self.events.send(SocketEvent::SendFailed", "                static ONCE: AtomicBool = AtomicBool::new(false);\n                if !ONCE.swap(true, Ordering::Relaxed) { let _ = self.events.send(SocketEvent::SendFailed"), ("err });\n                Ok(())", "err }); }\n                Ok(())")]),
 ("m2-source-before-dial", "run.rs", [("        if self.redial(started).await {\n            self.source = source;\n        }", "        self.source = source;\n        self.redial(started).await;")]),
 ("m3-udp-rx-at-close", "run.rs", [("        if self.args.mode == Mode::Reconnect {\n            self.session.connection.close", "        if self.args.mode == Mode::Reconnect {\n            self.udp_rx += self.session.connection.stats().udp_rx.bytes;\n            self.session.connection.close"), ("        self.udp_rx += old.connection.stats().udp_rx.bytes;\n", "        drop(old);\n")]),
]
import sys, subprocess, re, pathlib
src = pathlib.Path("/home/user/wt-pacs/lab/switch-client/src")
only = sys.argv[1:]
for name, f, edits in M:
    if only and name not in only: continue
    p = src / f; orig = p.read_text(); s = orig
    for old, new in edits:
        assert s.count(old) == 1, (name, old)
        s = s.replace(old, new)
    p.write_text(s)
    try:
        r = subprocess.run(["cargo", "test", "-q", "-p", "switch-client"], cwd="/home/user/wt-pacs/lab", capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        failed = sorted(set(re.findall(r"^    (\S+)$", out, re.M)))
        if "error[" in out: line = "BUILD ERROR " + re.search(r"error\[.*", out).group(0)
        elif failed: line = "killed by " + ", ".join(failed)
        else: line = "SURVIVED: " + (re.search(r"test result.*", out).group(0) if re.search(r"test result.*", out) else out[-200:])
    finally:
        p.write_text(orig)
    print(f"{name}: {line}", flush=True)
