import subprocess, sys, pathlib
root = pathlib.Path('/tmp/rv')
M = [
 ("close", "client/native/src/redial.rs", "            old.close();\n", "            drop(old);\n", "redial::tests"),
 ("rebind", "client/native/src/redial.rs", ".and_then(|s| self.endpoint.rebind_abstract(s))", ".map(drop)", "redial::tests"),
 ("re_asks_none", "client/native/src/redial.rs", "self.unsent = re_asks(&self.owed, self.fill).into();", "self.unsent = VecDeque::new();", "redial::tests"),
 ("re_asks_single", "client/native/src/redial.rs", ".map(|(frame, _)| FodMsg::RequestFrame { frame: *frame }));", ".take(0).map(|(frame, _)| FodMsg::RequestFrame { frame: *frame }));", "redial::tests"),
 ("stale", "client/native/src/redial.rs", "    away >= IDLE", "    away > IDLE", "redial::tests"),
 ("sixth_try", "client/native/src/redial.rs", "if self.failures >= TRIES {", "if self.failures > TRIES {", "redial::tests"),
 ("deadline", "client/native/src/redial.rs", "DIAL_DEADLINE * 2u32.pow(failures.min(TRIES))", "DIAL_DEADLINE", "redial::tests"),
 ("hook", "client/native/src/transport.rs", "        on_read(filled);\n", "", "transport::tests"),
 ("moved_reset", "client/native/src/redial.rs", "            self.failures = 0;\n            self.dial(next, \"os\");", "            self.dial(next, \"os\");", "redial::tests"),
 ("frame_reset", "client/native/src/redial.rs", "                        self.failures = 0;\n                    }\n                    Event::Refused", "                    }\n                    Event::Refused", "redial::tests"),
 ("refused_fill", "client/native/src/redial.rs", ".map_or(*frame, |(_, to)| to);", ".map_or(*frame, |_| *frame);", "redial::tests"),
]
for name, f, old, new, filt in [m for m in M if not sys.argv[1:] or m[0] in sys.argv[1:]]:
    p = root / f; src = p.read_text()
    assert src.count(old) == 1, name
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(["cargo", "test", "-q", "-p", "native-client", "--lib", filt], cwd=root, capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        verdict = "killed" if r.returncode else "SURVIVED"
        if "error[" in out: verdict = "build-error"
        print(name, verdict, [l for l in out.splitlines() if l.startswith("test result") or "panicked" in l or l.startswith("error")][-3:], flush=True)
    finally:
        p.write_text(src)
